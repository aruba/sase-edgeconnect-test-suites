import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrf_vrrp_ipv6,
    pytest.mark.test_tc_04_vrf_verify_VRRP_master_election_process_with_same_Peer_priority_advertisement_interval
]
class test_tc_04_vrf_verify_VRRP_master_election_process_with_same_Peer_priority_advertisement_interval(SystemVxoaVrfVRRPIPv6Temp,unittest.TestCase):
    """
    VRRPv3_05
    Verify the VRRP master election process with same Peer priority and advertisement interval.
    author: Natasha
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.vrrp_rest_type = 'gms'
        self.sp_names = ['keerthik-ecva', 'keerthik-ecvc']
        self.sps = []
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
        # SP session
        if len(self.sp_names) > 0:
            for name in self.sp_names:
                sp_conf = ApMgmGlobals.getApplianceByIndex(name)
                self.sps.append(sp_conf)
            self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.init()

    def init(self):
        self.vrrp_lan1 = (lab_credentials.get('ip6_0882'))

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
                    "version" : 3
                }
            },
            '1': {
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.vrrp_lan1,
                    "adv_timer": 5,
                    "priority": 130,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvc_vrrp_by_default",
                    "version": 3
                }
            }
        }

    def before(self):
        for sp, name in enumerate(self.sp_names):
            self.deleteVRRP(sp)

    def verifyTestScenarios(self):
        self.step.genStep("Configure vrrp on ecva and ecvc")
        self.configVRRPByRest(self.vrrp_cfg)
        self.verifyVRRPParams(self.vrrp_cfg)
        time.sleep(60)
        self.step.genStep("Verify ecva is elected as Master")
        content_ecva=applianceGetBySp(RestURL.VRRP,sp=self.sps[0])[0]
        content_ecvc=applianceGetBySp(RestURL.VRRP,sp=self.sps[1])[0]
        mode_ecva = content_ecva['mode']
        mode_ecvc = content_ecvc['mode']
        time.sleep(30)
        assert_equal(mode_ecva, 'master')
        assert_equal(mode_ecvc, 'backup')

    def test_tc_04_vrf_verify_VRRP_master_election_process_with_same_Peer_priority_advertisement_interval(self):
        self.SystemVxoaVrfVRRPIPv6Temp()


    def tearDown(self):
        try:
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[0])
            appliancePostBySp(RestURL.VRRP,data=[], sp=self.sps[1])
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


