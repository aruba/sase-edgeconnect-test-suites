from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.vrcli import *
#from templates.vxoa.system_vxoa_shaping_limits_temp import *
#from templates.vxoa.system_vxoa_shaping_limits_temp import SystemVxoaShapingLimitsTemp
import re

class SystemVxoaFastMTUDiscoveryTemp(SystemVxoaVRFTemp):
    """
        This is a template for Fast MTU Discovery testcases

        author: Nithya Veluswamy
        """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.spsessions = self.allspsessions
        self.spsessions = [self.spsessions[0],self.spsessions[2]]

        self.appliances=self.drive_data["appliances"]
        self.HA_apps=self.drive_data["HA_appliances"]
        self.tg_src_ip = self.tb_params['TGA2-ETH1']
        self.tg_dst_ip = self.tb_params['TGC2-ETH1']
        self.port = self.drive_data['tcp_port']
        #self.tg_ip = self.drive_data["tg_ip"]

        self.tg_names = self.drive_data['tg_names']
        self.wanem_name = self.drive_data['wanem_name']
        self.wanem_interfaces = self.drive_data['wanem_interfaces']
        self.wanem_interfaces1 = self.drive_data['wanem_interfaces1']

        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]

        self.ol_tunnel_name = self.drive_data['overlay_tunnel_name']
        self.ul_tunnel_name = self.drive_data['underlay_tunnel_name']
        self.ha_tunnel_name_ecva = self.drive_data['ha_tunnel_name_ecva']
        self.ha_tunnel_name_ecvb = self.drive_data['ha_tunnel_name_ecvb']
        self.ha_tunnel_name_ecvc = self.drive_data['ha_tunnel_name_ecvc']

        self.tgs_name = [self.traffic_src1, self.traffic_dst1]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
        ssh_private_key = None
        self.wanem_session = session.Wan_Emulator(self.wanems[0], ssh_private_key=ssh_private_key)

        self.init()
        # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def modWanemMtu(self, wanem, mtu_list=[1500, 1500, 1500],flap=True,interface_list=['eth1', 'eth2', 'eth3']):
        try:
            delay = 60
            index = 0
            # fixme may want to search for tunnel down to reduce delay

            for interface in interface_list:
                self.step.genInfo("Set ifconfig %s mtu %s" % (interface, mtu_list[index]))
                wanem.execute("ifconfig {0} mtu {1}".format(interface, mtu_list[index]))
                index = index+1
            if flap == True:
                for interface in interface_list:
                    wanem.execute("ifconfig {0} down".format(interface))
                self.step.genInfo('Network down, wait {0} seconds and bring up'.format(delay))
                time.sleep(delay)
                for interface in interface_list:
                    wanem.execute("ifconfig {0} up".format(interface))

            self.step.genInfo('Wait {0} seconds up'.format(60))
            time.sleep(60)
        finally:
            self.step.genInfo('MTU change to {0} in interfaces {1} done'.format(mtu_list,interface_list))

    def verifyTunnelMTU(self,sp_session,tunnel_name,exp_mtu):
        for i in range(0,5):
            show_op = sp_session.execute("show tunnel %s" % tunnel_name)
            act_mtu=re.findall(r" MTU:\s+(\S+)",show_op)[0]
            self.step.genInfo("Actual MTU: %s ,Expected MTU : %s" % (int(act_mtu),exp_mtu))
            if int(act_mtu) == exp_mtu:
                break
            else:
                self.step.genInfo("Sleeping for 10 Sec")
                time.sleep(10)

        assert_true(int(act_mtu) == exp_mtu, "Actual MTU Not as Expected")


    def verifyTunnelsinTunbugC0(self,sp_session,exp_max_tunnels):
        show_op = sp_session.execute("tunbug c0")
        act_max_tunnels = re.findall(r'Max allowed tunnels in MTU discovery : (\d+)\.',show_op)[0]
        self.step.genInfo("Max Tunnels allowed for MTU discovery is %s" % (act_max_tunnels))
        assert_true(int(act_max_tunnels) == exp_max_tunnels or int(act_max_tunnels) == exp_max_tunnels-1 or
                    int(act_max_tunnels) == exp_max_tunnels+1,"Max Tunnels allowed for MTU Discovery is not as expected")
        self.step.genInfo("Max Tunnels allowed for MTU Discovery is as expected")

    def update_deployment_bw_lic(self, sp=None, interface=None, int_in_bw={}, int_out_bw={}, sys_in_bw={},
                                 sys_out_bw={},ec_license='mini', inbound_shaping='enable'):
        self.step.genStep("Updating Deployment profile for %s" % str(sp['name']))

        sp_nepk = self.getApplianceID(sp['name'])
        sp_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(sp_nepk))

        index = 0
        for intf in sp_deployment['modeIfs']:
            if sp_deployment['modeIfs'][index]['ifName'] == interface:
                interface_index = index
            index = index + 1

        if int_in_bw != {}:
            sp_deployment['modeIfs'][interface_index]['applianceIPs'][0]['maxBW']['inbound'] = int_in_bw
        if int_out_bw != {}:
            sp_deployment['modeIfs'][interface_index]['applianceIPs'][0]['maxBW']['outbound'] = int_out_bw
        if ec_license == "mini":
            lic_data = {"ecMini": True, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "", "ecTierBW": 0}
        elif ec_license == 'base':
            lic_data = {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "", "ecTierBW": 0}
        elif ec_license == 'baseplus':
            lic_data = {"ecMini": False, "ecPlus": True, "ecBoost": False, "ecBoostBW": 0, "ecTier": "", "ecTierBW": 0}
        elif ec_license == '100 Mbps':
            lic_data = {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": ec_license,
                        "ecTierBW": 100000}
        elif ec_license == '500 Mbps':
            lic_data = {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": ec_license,
                        "ecTierBW": 500000}

        sp_deployment['sysConfig']['license'] = lic_data

        if sys_in_bw != {}:
            sp_deployment['sysConfig']['maxInBW'] = sys_in_bw
        if sys_out_bw != {}:
            sp_deployment['sysConfig']['maxBW'] = sys_out_bw

        if inbound_shaping == 'enable':
            sp_deployment['sysConfig']['maxInBWEnabled'] = True
        else:
            sp_deployment['sysConfig']['maxInBWEnabled'] = False

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(sp_nepk), sp_deployment)

    def EnableDisableAutoMTUD(self, label, action, mtu=1500):
        cur_cfg = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        label_id = self.get_label_ids(labels=[label])[0]
        if action == 'enable':
            self.step.genStep("Enabling Auto MTU for Label %s" % label)
            cur_cfg['settings'][str(label_id)]['autoMtu'] = True
        else:
            self.step.genStep("Disabling Auto MTU for Label %s and setting MTU as %s" % (label,mtu))
            cur_cfg['settings'][str(label_id)]['autoMtu'] = False
            cur_cfg['settings'][str(label_id)]['mtu'] = mtu

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, cur_cfg)

    def flap_sp_interface(self, spsession, interface):

        self.step.genStep("Flapping SP Interface %s" % interface)
        spsession.execute("interface %s shutdown" % interface)
        time.sleep(20)
        spsession.execute("no interface %s shutdown" % interface)
        time.sleep(20)

    def setTunnelTypeforLables(self,labels_list,tunnel_type):
        self.step.genInfo("Setting labels %s to tunnel type %s" % (labels_list,tunnel_type))
        label_ids = self.get_label_ids(labels_list)
        cur_cfg = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        self.step.genInfo(cur_cfg)
        for label_id in label_ids:
            cur_cfg['settings'][label_id]['mode'] = tunnel_type

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, cur_cfg)

    def getAuditLog(self, start_time=None, end_time=None, limit=100, log_level=1,duration=5):
        url = "action?startTime=%d&endTime=%d&limit=%d&logLevel=%d&&"
        if start_time == None and end_time == None:
            end_time = time.time()
            start_time = end_time - duration * 60
        result = getGmsRestSession(url % (start_time * 1000, end_time * 1000, limit, log_level))
        end_date_time = datetime.datetime.fromtimestamp(end_time).strftime("%Y-%m-%d %H:%M:%S")
        start_date_time = datetime.datetime.fromtimestamp(start_time).strftime("%Y-%m-%d %H:%M:%S")
        self.step.genInfo("Start Time:%s,End Time:%s" % (start_date_time,end_date_time))
        for log in result:
            self.step.genInfo(log)
        return result

    def verifyMTUDInAuditLogs(self,peer1_session,peer2_session,pattern,validate):

        applianceCliToShell(peer1_session)
        applianceCliToShell(peer2_session)
        self.step.genStep('Verify text in var/log/messages')
        var_log1 = peer1_session.execute("grep MTU /var/log/messages")
        var_log2 = peer2_session.execute("grep MTU /var/log/messages")
        self.step.genInfo("var/log/messages in Peer1 %s" % var_log1)
        self.step.genInfo("var/log/messages in Peer2 %s" % var_log2)

        var_log_msg_FAST_MTU_Succeeded1 = peer1_session.execute(
            'grep %s /var/log/messages ' % pattern)
        var_log_msg_FAST_MTU_Succeeded2 = peer2_session.execute(
            'grep %s /var/log/messages ' % pattern)
        if validate == True:
            assert_true(var_log_msg_FAST_MTU_Succeeded1)
            assert_true(var_log_msg_FAST_MTU_Succeeded2)
        elif validate == False:
            assert_false(var_log_msg_FAST_MTU_Succeeded1)
            assert_false(var_log_msg_FAST_MTU_Succeeded2)
        applianceShellToCli(peer1_session)
        applianceShellToCli(peer2_session)

    def SystemVxoaFastMTUDiscovery(self):
        pass

    def tearDown(self):
        self.removeBIO()





