import pytest
import lab_credentials
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_VXOA_69623_TE_1179_verify_pt_traffic_when_tunnel_is_down
]
class test_VXOA_69623_TE_1179_verify_pt_traffic_when_tunnel_is_down(SystemVxoaTemp, TestCase):
    """
    Steps :-
        1. Enable HA over ecva & ecvb
        2. Configure Vrrp
        3. Create a BIO
        4. Send icmp traffic and verify the flows

    author: Vikas
    Category/group:HA
    CFD: TE-1179 & VXOA-69623
    Supported version: 9.4.0+

    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.nepks = [self.getApplianceID(self.sp1['name']), self.getApplianceID(self.sp2['name'])]
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.gmsrest = GmsRest()
        self.overlay_name="Test"
        self.testbed_details=GmsTestGlobals().getTestbed()
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.src_ip=self.tb_params['TG1_DPIP']
        self.dst_ip=self.tb_params['ecva_lan2_ip']
        self.tg_name='autovrf-tga' # This value is only used for verifying that the correct session is formed
        self.expected_flow_data={
            'Configured Tx Action': 'pass-through',
            'Tx Action' : 'pass-through-unshaped',
            'WAN routing' : 'pass-through-unshaped (lan0)',
            'Overlay' : self.overlay_name
        }
        self.base_init()

    def test_VXOA_69623_TE_1179_verify_pt_traffic_when_tunnel_is_down(self):
        self.step.genStep("Enable HA between ecva and ecvb")
        self.createHAgroup(appliance1=self.sp1['name'], appliance2=self.sp2['name'])
        time.sleep(30)
        self.step.genStep("Config VRRP")
        self.step.genInfo("Removing if any vrrp present")
        vrrp_status=getGmsRestSession(GmsRestURL.GMS_VRRP_NEPK %(self.nepks[0], 'false'))
        if len(vrrp_status) != 0:
            self.deleteVRRP(self.sp1['name'])
            time.sleep(20)
            self.deleteVRRP(self.sp2['name'])
            time.sleep(20)
        self.step.genInfo("Configuring Vrrp")
        self.conf_vrrp(prio= '128',vrrp_ip=self.tb_params['autovrf-tga-eth1'],sps=self.sp1, masterip=self.tb_params['ecva-lan0-ip'])
        self.conf_vrrp(prio='120', vrrp_ip=self.tb_params['autovrf-tga-eth1'], sps=self.sp2, masterip=self.tb_params['ecva-lan0-ip'])
        time.sleep(60)
        self.step.genStep("Create a BIO")
        BIO_details={'name': self.overlay_name,
                       'wanPorts': {"primary": ['2', '1'], "backup": []},
                       'boostTraffic': True,
                       'zoneId': 0,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay"], "localBreakout": {"primary": [], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO(BIOdetail=BIO_details)
        self.applyBIO(BIO=self.overlay_name)
        time.sleep(100)
        self.step.genStep("Send ICMP traffic and verify the flows")
        self.tg=createSpecificTgInfos(self.testbed_details.testbed['components']['autovrf-tga']['name'], 'full')[0]
        assert_true(self.tg['name'] == self.tg_name, "Session is not formed with correct tg")
        cmd=f"ping {self.dst_ip} &"
        self.tg['tgsess'].execute(cmd)
        time.sleep(10)
        self.step.genInfo("Verify the traffic")
        self.verifyFlowsCount(1, ports='0', protocol='icmp', sp=self.sp1, src_ip=self.src_ip, dst_ip=self.dst_ip)
        details =self.getFlowDetailRest(port='0', index=0, src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1)
        assert_true(self.expected_flow_data['Configured Tx Action'] == details['General']['Route']['Configured Tx Action'],"Flow Details don't match")
        assert_true(self.expected_flow_data['Tx Action'] == details['General']['Route']['Tx Action'],"Flow is not as expected")
        assert_true(self.expected_flow_data['WAN routing'] == details['General']['Route']['WAN routing'],"Flow is not as expected")
        assert_true(self.expected_flow_data['Overlay']== details['General']['Route']['Overlay'],"Overlay is not as expected")

    def tearDown(self):
        try:
            self.step.genInfo("Deleting the overlay created")
            self.removeBIO()
            self.step.genInfo("Deleteing the HA Group")
            self.deleteHAgroup()
            self.step.genInfo("Deleting VRRP Config")
            self.deleteVRRP(self.sp1['name'])
            time.sleep(20)
            self.deleteVRRP(self.sp2['name'])
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.tg = createSpecificTgInfos(self.testbed_details.testbed['components']['autovrf-tga']['name'], 'full')[
                0]
            self.tg['tgsess'].execute("pkill ping")

    def conf_vrrp(self,prio,vrrp_ip,sps,advtimer=1,auth=lab_credentials.get('vrrp_auth'),groupId="1",masterip=""):
        "Configure vrrp on appliance"
        data_ecv = [{"id": 0, "pkt_trace": False, "adv_timer": advtimer, "preempt": True, "holddown": 10, "groupId": groupId,
                      "auth": auth, "desc": "", "enable": "Up", "priority": prio, "vipaddr": vrrp_ip,
                      "interface": "lan0", "mode": "", "master_transitions": "", "masterip": masterip, "uptime": "",
                      "vipowner": False, "vmac": ""}]
        appliancePostBySp("vrrp", data_ecv, sp=sps)

    def deleteVRRP(self, sp=0):
        self.step.genStep('Delete all existing VRRP configuration')
        self.spsession[sp].execute('no cli session paging enable')
        output = self.spsession[sp].execute('show vrrp brief')
        lines = output.split("\r\n")
        lines_count = len(lines)
        for j in range(lines_count):
            row = lines[j].strip().split()
            if row[0] != "show" and row[0] != "Intf" and row[0] != "%":
                self.spsession[sp].execute('no interface %s vrrp %s' % (row[0], row[1]))
        self.spsession[sp].execute('wr m')