import lab_credentials
import pytest
import re
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from api.cli.vspherecli import VsphereCli
from api.common.appliancecli import *
from api.common.appliancerestsession import *
from datetime import datetime

pytestmark = [
    pytest.mark.systemtest_TE_1381_VXOA_76981,
    pytest.mark.test_TE_1381_Quiescent_timer_change
]
class test_TE_1381_Quiescent_timer_change(SystemVxoaTemp, TestCase):
    """
    VXOA-: Automation for CFD VXOA-68519 TE-1381 quiescent_timer_change
    author: Nithya Veluswamy
    Category/group: Quiescent Timer SDWAN Tunnel
    CFD: TE-1381 VXOA 76981
    Supported version:
    Test Steps:
    1. Shutdown Lan1 & Lan0 on ECVA & ECVB
    2. Assign Labels to Wan ports
    3. Configure & Apply BIO Catchall
    4. Verify all Tunnels
    5. Wait for 250Sec for Tunnels to go to idle state
    6. Send traffic from TGA2 to TGC2
    8. Set quiescent timer to 30 Sec
    9. Login to vsphere and bring down wanem eth1 interface
    10. Run grep command on ECVA
    11. Find the time taken for all the tunnels to come down
    12. Verify if the time is less that 100 Sec (30+30+keepalive 30 = ~90)
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.testbed_name = ApMgmGlobals.getTestbed().name
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.gmsrest = GmsRest()
        self.sps = GmsTestGlobals().getTestbed().SPs()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.sp3 = self.sps[2]
        self.sp4 = self.sps[3]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.ha_link1 = re.search("\w+-(\w+\d+)",self.tb_para["HA_AB-INTF1"]).group(1)
        self.ha_link2 = re.search("\w+-(\w+\d+)",self.tb_para["HA_AB-INTF2"]).group(1)
        self.vrrp_link1 = re.search("\w+-(\w+\d+)",self.tb_para["VRRP_AB-INTF1"]).group(1)
        self.vrrp_link2 = re.search("\w+-(\w+\d+)",self.tb_para["VRRP_AB-INTF2"]).group(1)

        self.tgs_name = self.drive_data['tg_names']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.src_tg_sess = self.tgs[0]['tgsess']
        self.dest_tg_session = self.tgs[1]['tgsess']
        self.dest_ip = self.tb_para["TGC2-ETH1"]

        self.vsphere_ip_addr = self.tb_para['VSPHERE-IPADRR']
        self.vsphere_username = self.tb_para['VSPHERE-USERNAME']
        self.vsphere_passwd = self.tb_para['VSPHERE-PASSWORD']
        self.vsphere_cli = VsphereCli(self.vsphere_ip_addr, self.vsphere_username,
                                    self.vsphere_passwd)
        self.vsphere_cli.create_session()
        self.vm = self.drive_data['wanem_vm_name'][0]
        self.vm1 = self.drive_data['wanem_vm_name'][1]

        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))

    def configQTKeepAliveTime(self, keepalive=None, udp_flow_timeout=None):
        """
        Change config License & Registration on VXOA
        :param keepalive:
        :param udp_flow_timeout:
        :return:
        """
        self.step.genStep("######## Get System Information. ########")
        system_tmp = applianceGet(RestURL.SYSTEM)

        if(keepalive!=None):
            setting = {"quies_tun_ka_intvl": keepalive}
        if (udp_flow_timeout!=None):
            setting = {"udp_inact_time": udp_flow_timeout}

        self.step.genStep("######## Change configuretion.######## ")
        for key, d in list(setting.items()):
            system_tmp[key] = d
        res = appliancePost(RestURL.SYSTEM, system_tmp)
        self.step.genInfo(res)
        time.sleep(5)


    def check_bonded_tunnel_status(self, sp_session=None, tunnel='all', expected_admin_status='up',
                                   expected_oper_status='Up - Active'):
        command = "show tunnel summary"
        tunnel_data = sp_session.execute(command)
        lines = tunnel_data.splitlines()

        bon_tun_admin_status = []
        bon_tun_oper_status = []
        for line in lines:
            bon_tun_lines = re.search(
                "^bondedTunnel_\d+\s+([a-z]+)\s+([A-Z][a-z]+ \- [A-Z][a-z]+)\s+\d+\s+.*", line)
            if bon_tun_lines != None:
                self.step.genInfo(bon_tun_lines.groups(1)[0])
                self.step.genInfo(bon_tun_lines.groups(1)[1])
                bon_tun_admin_status.append(bon_tun_lines.groups(1)[0])
                bon_tun_oper_status.append(bon_tun_lines.groups(1)[1])
        self.step.genInfo(bon_tun_admin_status)
        self.step.genInfo(bon_tun_oper_status)
        for status in bon_tun_admin_status:
            assert_true(status == expected_admin_status)
        for sts in bon_tun_oper_status:
            assert_true(sts == expected_oper_status)

    def get_network_address(self,ip, mask):
        network = ipaddress.IPv4Network(ip + '/' + mask, strict=False)
        return network.network_address


    def test_TE_1381_VXOA_76981_Quiescent_timer_change(self):
        self.step.genStep("######## Shutdown Lan1 (HA) & Lan0 (VRRP) on ECVA & ECVB ########")
        self.spsessions[0].execute("interface %s shutdown" % self.ha_link1)
        self.spsessions[1].execute("interface %s shutdown" % self.ha_link2)
        self.spsessions[0].execute("interface %s shutdown" % self.vrrp_link1)
        self.spsessions[1].execute("interface %s shutdown" % self.vrrp_link2)

        self.step.genStep("######## Create & Assign Labels to Wan ports ########")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[1], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[2], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[3], lable="MPLS1", type="wan")

        self.step.genStep("######## Configure & Apply BIO Catchall ########")
        wan_label_id1 = self.get_label_id(label_names=["MPLS1"], int_type='wan')

        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": wan_label_id1, "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":"
                                       "{\"permit\":true,\"comment\":\"\"}}}},\"options\":"
                                       "{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO()
        time.sleep(120)

        self.step.genStep(" ######## Verify all Tunnels - 'Up-Active' ########")
        self.check_bonded_tunnel_status(sp_session=self.spsessions[0])
        self.check_bonded_tunnel_status(sp_session=self.spsessions[1])
        self.check_bonded_tunnel_status(sp_session=self.spsessions[2])
        self.check_bonded_tunnel_status(sp_session=self.spsessions[3])

        self.step.genStep("######## Wait for 250 Sec for Tunnels to go to idle state ########")
        time.sleep(250)

        self.step.genStep("######## Verify all Tunnels - 'Up-Idle' ########")

        self.check_bonded_tunnel_status(sp_session=self.spsessions[0],expected_oper_status="Up - Idle")
        self.check_bonded_tunnel_status(sp_session=self.spsessions[1],expected_oper_status="Up - Idle")
        self.check_bonded_tunnel_status(sp_session=self.spsessions[2],expected_oper_status="Up - Idle")
        self.check_bonded_tunnel_status(sp_session=self.spsessions[3],expected_oper_status="Up - Idle")

        self.step.genStep("######## Add TG Routes ########")
        self.tgc2_eth1 = self.tb_para['TGC2-ETH1'] # <redacted-ip>
        self.tgc2_net = self.get_network_address(self.tgc2_eth1,("255.255.255.0"))

        self.ecvc_lan2 = self.tb_para['ECVC-LAN2'] #<redacted-ip>

        self.tga2_eth1 = self.tb_para["TGA2-ETH1"] #<redacted-ip>
        self.tga2_net = self.get_network_address(self.tga2_eth1,("255.255.255.0"))

        self.ecva_lan2 = self.tb_para["ECVA-LAN2"]  # <redacted-ip>

        # self.src_tg_sess.execute("ip route add <redacted-ip>/24 via <redacted-ip>")
        # self.dest_tg_session.execute("ip route add <redacted-ip>/24 via <redacted-ip>")

        self.src_tg_sess.execute("ip route add %s via %s" % (self.tgc2_net,self.ecva_lan2))
        self.dest_tg_session.execute("ip route add %s via %s" % (self.tga2_net,self.ecvc_lan2))

        # self.src_tg_sess.execute("ip route add <redacted-ip>/24 via <redacted-ip>")
        # self.dest_tg_session.execute("ip route add <redacted-ip>/24 via <redacted-ip>")

        self.src_tg_sess.execute("ip route add %s via %s" % (self.tgc2_net,self.ecva_lan2))
        self.dest_tg_session.execute("ip route add %s via %s" % (self.tga2_net,self.ecvc_lan2))

        self.step.genStep("######## Send traffic from TGA2 to TGC2 ########")
        ping_output = self.src_tg_sess.execute("ping %s -c 1" % self.dest_ip)
        self.step.genInfo("PING OUTPUT : %s" % ping_output)

        self.step.genStep("######## Verify if PING is successful ########")
        if re.search("1 received",ping_output):
            self.step.genInfo("PING SUCCESSFUL")
        else:
            self.step.genInfo("PING FAILED")
            assert("PING FAILED")

        self.spsessions[0].execute("show tunnel summary")

        self.step.genStep("######## Change quiescent timer to 30 Sec ########")
        self.configQTKeepAliveTime(keepalive=30)
        time.sleep(20)
        self.spsessions[0].execute("logging files rotation force")
        # Move from Appliance CLI to shell
        applianceCliToShell(self.spsessions[0])

        self.vm = self.drive_data['wanem_vm_name'][0]
        self.vm1 = self.drive_data['wanem_vm_name'][1]

        self.step.genStep("######## Login to vsphere and bring down wan0 interface on the remote "
                          "side ie wanem ########")
        self.vsphere_cli.shutdown_interface_on_vm(vm_name=self.vm,vm_file_name=self.vm1,
                                             interface="ethernet1")
        time.sleep(300)

        self.step.genStep("######## Run grep command on ECVA ########")
        output = self.spsessions[0].execute("grep -aiE 'interface wan0 is |OPER_DOWN|send count|wan0 link state' /var/log/messages")
        self.step.genInfo("Var Log Message : %s" % output )
        self.step.genStep("######## Move from appliance shell to CLI ########")
        applianceShellToCli(self.spsessions[0])

        self.step.genStep("######## Find the time taken for all the tunnels to come down ########")
        from datetime import datetime
        if self.beyond9600:
            #2025-09-15T00:42:01.004254-07:00
            time_list = re.findall("\d\d\d\d-\d\d-\d\dT\d\d:\d\d:\d\d", output)
        else:
            #May 26 04:28:57 2025 SQA-AUTO17-ECVA tunneld[26529]: CPU 0 TID 1140217487222208: [
            time_list = re.findall("[A-Za-z]+\s+\d+\s+\d+:\d+:\d+\s+\d+", output)
        self.step.genInfo("Timelist : %s" % time_list)
        final_time_list = []
        for time_item in time_list:
            time_item=time_item.strip()
            final_time_list.append(time_item)

        assert_true(len(time_list) > 4, "All tunnels did not go down after Remote end failure")

        if self.beyond9600:
            strt_time = datetime.strptime(final_time_list[0], "%Y-%m-%dT%H:%M:%S")
            stop_time = datetime.strptime(final_time_list[-1], "%Y-%m-%dT%H:%M:%S")
        else:
            strt_time = datetime.strptime(final_time_list[0], "%b %d %H:%M:%S %Y")
            stop_time = datetime.strptime(final_time_list[-1], "%b %d %H:%M:%S %Y")

        time_taken = (stop_time - strt_time).total_seconds()
        self.step.genInfo("Time taken for all tunnels to come down is %s " % time_taken)

        self.step.genStep("######## Verify if the time is less that 100 Sec ########")
        assert_true(time_taken < 100,"It takes More than 100 Sec for all the tunnels to go down "
                                    "after remote interface down when Q. Timer is 30 sec")

        time.sleep(15)

    def tearDown(self):
        self.step.genStep("######## Unshut ECVA interface on VM ########")
        self.vsphere_cli.unshutdown_interface_on_vm(vm_name=self.vm, vm_file_name=self.vm1,
                                                    interface="ethernet1")
        self.step.genStep("######## Close Vsphere Session ########")
        self.vsphere_cli.close_session()

        self.step.genStep(" ######## Remove BIO ########")
        self.removeBIO()

        self.step.genStep("######## Change quiescent timer to 60 Sec ########")
        self.configQTKeepAliveTime(keepalive=60)
