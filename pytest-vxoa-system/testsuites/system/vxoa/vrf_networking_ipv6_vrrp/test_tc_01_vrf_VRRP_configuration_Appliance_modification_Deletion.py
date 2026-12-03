import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrf_vrrp_ipv6,
    pytest.mark.test_tc_01_vrf_VRRP_configuration_Appliance_modification_Deletion
]
class test_tc_01_vrf_VRRP_configuration_Appliance_modification_Deletion(SystemVxoaVrfVRRPIPv6Temp, TestCase):
    """
    VRRPv3_01: Verify VRRP configuration from Appliance, modification and un-configuration is successful;
    VRRPv3_06:Verify the VRRP master election process when a new router with higher priority is configured
    VRRPv3_12: Verification of VRRP functionality with non-default advertisement interval
    author: Natasha
    """
    def init(self):
        # Rest Type: user vxoa or gms rest api;
        self.vrrp_rest_type = 'vxoa'

    def before(self):
        for sp, name in enumerate(self.sp_names):
            self.deleteVRRP(sp)

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")


        self.vrrp_lan1 = (lab_credentials.get('ip6_0882'))
        self.vrrp_lan2 = (lab_credentials.get('ip6_0883'))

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
                    "adv_timer": 1,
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
                    "adv_timer": 1,
                    "priority": 100,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvc_vrrp_by_default",
                    "version": 3
                }
            }
        }

        # VRRP Modify
        self.vrrp_mfg = {
            # SP
            '0': {
                # Group ID
                '200': {
                    "group_id": 200,
                    "interface": "lan2",
                    "enable": "Up",
                    "vipaddr": self.vrrp_lan2,
                    "adv_timer": 5,
                    "priority": 230,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvb_vrrp_by_Modify",
                    "version": 3
                }
            },
            '1': {
                '200': {
                    "group_id": 200,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.vrrp_lan2,
                    "adv_timer": 5,
                    "priority": 128,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvc_vrrp_by_Modify",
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

        # GMS REST
        self.gms_rest = GmsRest()
        # Appliances
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo(appliances)



    def verifyTestScenarios(self):

        self.configVRRPByRest(self.vrrp_cfg)
        self.verifyVRRPParams(self.vrrp_cfg)
        time.sleep(30)

        self.step.genStep("Verify ecva is elected as Master with higher priority")
        content_ecva=applianceGetBySp(RestURL.VRRP,sp=self.sps[0])[0]
        content_ecvc=applianceGetBySp(RestURL.VRRP,sp=self.sps[1])[0]
        mode_ecva = content_ecva['mode']
        mode_ecvc = content_ecvc['mode']
        assert_equal(mode_ecva, 'master')
        assert_equal(mode_ecvc, 'backup')

        self.configVRRPByRest(self.vrrp_mfg)
        self.verifyVRRPParams(self.vrrp_mfg)
        time.sleep(30)
        self.step.genStep("Verify ecva is elected as Master with higher priority")
        content_ecva=applianceGetBySp(RestURL.VRRP,sp=self.sps[0])[0]
        content_ecvc=applianceGetBySp(RestURL.VRRP,sp=self.sps[1])[0]
        mode_ecva = content_ecva['mode']
        mode_ecvc = content_ecvc['mode']
        assert_equal(mode_ecva, 'master')
        assert_equal(mode_ecvc, 'backup')

        self.step.genStep('Verify VRRP configurations are retained after save and reboot.')
        self.rebootAppliance(0)
        self.rebootAppliance(1)
        self.verifyVRRPParams(self.vrrp_mfg)

        self.deleteVRRPByRest()
        self.verifyVRRPDeleteByRest()

    def test_tc_01_vrf_VRRP_configuration_Appliance_modification_Deletion(self):
        self.SystemVxoaVrfVRRPIPv6Temp()
