import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrf_vrrp_ipv6,
    pytest.mark.test_tc_02_vrf_VRRP_GMS_configuration_modification_Deletion
]
class test_tc_02_vrf_VRRP_GMS_configuration_modification_Deletion(SystemVxoaVrfVRRPIPv6Temp, TestCase):
    """
    VRRPv3_02: Verify VRRP configuration from GMS, modification and un-configuration is successful;
    author: Natasha
    """
    def init(self):
        # Rest Type: user vxoa or gms rest api;
        self.vrrp_rest_type = 'gms'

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
        self.vrrp_rest_type = 'gms'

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
        # nePk
        a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        self.sp_nepk = [a_ne, c_ne]


    def verifyTestScenarios(self):

        self.configVRRPByRest(self.vrrp_cfg)
        self.verifyVRRPParams(self.vrrp_cfg)

        self.configVRRPByRest(self.vrrp_mfg)
        self.verifyVRRPParams(self.vrrp_mfg)

        self.step.genStep('Verify VRRP configurations are retained after save and reboot.')
        self.rebootAppliance(0)
        self.rebootAppliance(1)
        self.verifyVRRPParams(self.vrrp_mfg)

        self.deleteVRRPByRest()
        self.verifyVRRPDeleteByRest()

    def test_tc_02_vrf_VRRP_GMS_configuration_modification_Deletion(self):
        self.SystemVxoaVrfVRRPIPv6Temp()
