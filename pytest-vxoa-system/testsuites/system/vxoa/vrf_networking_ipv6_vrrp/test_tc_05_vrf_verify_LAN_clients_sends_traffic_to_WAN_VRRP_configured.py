import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.system_vxoa_vrf_vrrp_ipv6,
    pytest.mark.test_tc_05_vrf_verify_LAN_clients_sends_traffic_to_WAN_VRRP_configured
]
class test_tc_05_vrf_verify_LAN_clients_sends_traffic_to_WAN_VRRP_configured(SystemVxoaVrfVRRPIPv6Temp,TestCase):
    """
    VRRPv3_10: Verify that LAN clients can send the traffic to WAN seamlessly with VRRP configured on the appliances
    VRRPv3_08: Verify the re-election between the backup routers when the Master goes down
    author: Natasha
    """
    def init(self):
        # Rest Type: user vxoa or gms rest api;
        self.vrrp_rest_type = 'vxoa'


    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        # GMS REST
        self.gmsrest = GmsRest()
        self.fCli = FlowsCli()

        self.vrrp_lan1 = (lab_credentials.get('ip6_0882'))

        # SPs
        self.sp_names = ['keerthik-ecva', 'keerthik-ecvc']
        self.sps = []

        # VRRP Config
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 10,
                    "interface": "lan2",
                    "enable": "Up",
                    "vipaddr": self.vrrp_lan1,
                    "adv_timer": 10,
                    "priority": 130,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvb_vrrp_by_default",
                    "version" : 3
                }
            },
            '1': {
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.vrrp_lan1,
                    "adv_timer": 10,
                    "priority": 128,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvc_vrrp_by_default",
                    "version": 3
                }
            }
        }

         # Rest Type: user vxoa or gms rest api;
        self.vrrp_rest_type = 'vxoa'

        # reset vrrp at teardown
        self.vrrp_reset = 1

        # Overwrite init() to initialize variables
        self.init()

        # SP session
        if len(self.sp_names) > 0:
            for name in self.sp_names:
                sp_conf = ApMgmGlobals.getApplianceByIndex(name)
                self.sps.append(sp_conf)
            self.spsessions = [ApplianceSession(x) for x in self.sps]


        self.tgs_name = ['keerthik-tgc', 'keerthik-tgb']
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.tgs[0]['datapath_ip']=(lab_credentials.get('ip6_0880'))
        self.tgs[1]['datapath_ip']=(lab_credentials.get('ip6_0873'))



    def verifyTestScenarios(self):
        self.createBIO_vrf()
        self.configVRRPByRest(self.vrrp_cfg)
        self.verifyVRRPParams(self.vrrp_cfg)
        self.abortTraffic()
        self.verifyFlowEmpty(self.spsessions[0])
        self.sendTraffic()
        self.verifyFlowRouting('to_keerthik-ecvb_Testol01', 'to_keerthik-ecvb_Testol01', 'lan2', '20001 (ACL: 1000)',self.sps[0])
        self.abortTraffic()
        self.step.genStep("Shutdown the lan2 interface of ECVa")
        self.shut_interface('lan2',self.spsessions[0])
        time.sleep(30)
        self.step.genStep("Verify that Appliance ECVC transitions to VRRP Master state and ECVa becomes backup.")
        content_ecva_2=applianceGetBySp("vrrp",sp=self.sps[0])[0]
        content_ecvc_2=applianceGetBySp("vrrp",sp=self.sps[1])[0]
        mode_ecva_2=content_ecva_2['mode']
        mode_ecvc_2=content_ecvc_2['mode']
        assert_true('init' in mode_ecva_2)
        assert_true('master' in mode_ecvc_2)


    def test_tc_05_vrf_verify_LAN_clients_sends_traffic_to_WAN_VRRP_configured(self):
        self.SystemVxoaVrfVRRPIPv6Temp()


    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.deleteVRRPByRest()
            clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)