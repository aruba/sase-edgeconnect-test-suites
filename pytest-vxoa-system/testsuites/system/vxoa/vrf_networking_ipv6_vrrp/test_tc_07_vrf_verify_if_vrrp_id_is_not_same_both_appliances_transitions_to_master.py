import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrf_vrrp_ipv6,
    pytest.mark.test_tc_07_vrf_verify_if_vrrp_id_is_not_same_both_appliances_transitions_to_master
]
class test_tc_07_vrf_verify_if_vrrp_id_is_not_same_both_appliances_transitions_to_master(SystemVxoaVrfVRRPIPv6Temp,unittest.TestCase):
    """
    VRRPv3_17
    Verify that if the VRRP ID is not same, both the appliances transitions to Master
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
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")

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
                    "adv_timer": 5,
                    "priority": 130,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvb_vrrp_by_default",
                    "version": 3
                }
            },
            '1': {
                '10': {
                    "group_id": 20,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.vrrp_lan1,
                    "adv_timer": 5,
                    "priority": 100,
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

    def verifyTestScenarios(self):

        self.configVRRPByRest(self.vrrp_cfg)
        self.verifyVRRPParams(self.vrrp_cfg)

        time.sleep(10)
        self.step.genStep("The mode of VRRP configured at the beginning is backup on ecvb,ecvc")
        content_ecva = applianceGetBySp("vrrp", sp=self.sps[0])[0]
        content_ecvc = applianceGetBySp("vrrp", sp=self.sps[1])[0]
        mode_ecva = content_ecva['mode']
        mode_ecvc = content_ecvc['mode']

        time.sleep(30)
        assert_equal(mode_ecva, 'master')
        assert_equal(mode_ecvc, 'master')

    def test_tc_07_vrf_verify_if_vrrp_id_is_not_same_both_appliances_transitions_to_master(self):
        self.SystemVxoaVrfVRRPIPv6Temp()

    def tearDown(self):
        try:
            self.step.genStep("delete vrrp on ecvb,ecvc")
            self.deleteVRRPByRest()

            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)