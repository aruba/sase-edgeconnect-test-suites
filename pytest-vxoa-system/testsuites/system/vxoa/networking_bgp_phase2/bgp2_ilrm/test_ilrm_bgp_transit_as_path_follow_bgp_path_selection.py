import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_transit,
    pytest.mark.TestILRMTransitASPathFollowedBGPPathSelection
]
class TestILRMTransitASPathFollowedBGPPathSelection(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29935: ILRM 4 Port, BGP-Branch-Transit, As-Path, BGP path selection should be followed

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvc', 'sqabgp3-ecvd']
        # VRs
        self.vr_names = ['sqabgp3-VR7', 'sqabgp3-VR8']
        # config VR7 as iBGP
        self.bgp_asn[3] = self.bgp_asn[2]
        self.nbr_asn[7] = self.bgp_asn[2]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[2], self.router_id[2], self.bgp_redistribute],
                'neighbor': [
                    [self.vr7_g2, self.nbr_asn[7], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr8_g2, self.nbr_asn[8], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[1], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[2]
            },
            '1': {
                'config': [self.bgp_enable, self.bgp_asn[3], self.router_id[3], self.bgp_redistribute],
                'neighbor': [
                    [self.vr7_g2, self.nbr_asn[7], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[2], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr8_g2, self.nbr_asn[8], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[3], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[2]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[7],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[7],
                'metric': self.vr_bgp_med[7],
                'neighbor': [
                    [self.ecvc_wan0, self.bgp_asn[2], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0],
                    [self.ecvd_wan0, self.bgp_asn[3], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[7]
            },
            '1': {
                'asn': self.nbr_asn[8],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[8],
                'metric': self.vr_bgp_med[8],
                'neighbor': [
                    [self.ecvc_wan1, self.bgp_asn[2], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0],
                    [self.ecvd_wan1, self.bgp_asn[3], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[8]
            }
        }

    def verifyBGPBehavior(self):
        self.step.genStep("Sleep 45 seconds")
        time.sleep(45)

        self.step.genStep("BGP path selection algorithm should be honored: Lower AS-Path should be preferred")
        user_subnet = self.bgp_on_sp['0']['subnet'][0]
        self.step.genStep("Check subnet %s advertised to VR, Lower AS-Path nbr preferred" % user_subnet)
        best_path = getVRSpecifyRoute(self.vrs[1]['vr_sess'], user_subnet, bestpath=1)
        self.step.genInfo(best_path)

        matched_str = "from %s" % self.ecvc_wan1 if self.as_path[1] < self.as_path[3] else self.ecvd_wan1
        self.step.genStep("Lower AS-Path: %d, Expected: %s" % (min(self.as_path[1],self.as_path[3]), matched_str))
        assert_true(matched_str in best_path)

    def test_ILRMTransitASPathFollowedBGPPathSelection(self):
        self.systemVxoaBGPPhaseTwoTemp()