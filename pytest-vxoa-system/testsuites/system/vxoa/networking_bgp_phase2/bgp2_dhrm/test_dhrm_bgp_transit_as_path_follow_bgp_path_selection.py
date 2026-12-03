import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_transit,
    pytest.mark.TestDHRMTransitASPathFollowedBGPPathSelection
]
class TestDHRMTransitASPathFollowedBGPPathSelection(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30007: DHRM, BGP-Branch-Transit, As-Path, BGP path selection should be followed

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecve']
        # VRs
        self.vr_names = ['sqabgp3-VR10', 'sqabgp3-VR11']
        # config VR10 as iBGP
        self.nbr_asn[10] = self.bgp_asn[4]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[4], self.router_id[4], self.bgp_redistribute],
                'neighbor': [
                    [self.vr10_g2, self.nbr_asn[10], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_g2, self.nbr_asn[11], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[1], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_v3, self.nbr_asn[11], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[2], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[4]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[10],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[10],
                'metric': self.vr_bgp_med[10],
                'neighbor': [
                    [self.ecve_wan0, self.bgp_asn[4], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[10]
            },
            '1': {
                'asn': self.nbr_asn[11],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[11],
                'metric': self.vr_bgp_med[11],
                'neighbor': [
                    [self.ecve_lan0, self.bgp_asn[4], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0],
                    [self.ecve_vn30, self.bgp_asn[4], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[11]
            }
        }

    def verifyBGPBehavior(self):
        self.step.genStep("BGP path selection algorithm should be honored: Lower AS-Path should be preferred")
        user_subnet = self.bgp_on_sp['0']['subnet'][0]
        self.step.genStep("Check subnet %s advertised to VR, Lower AS-Path nbr preferred" % user_subnet)
        best_path = getVRSpecifyRoute(self.vrs[1]['vr_sess'], user_subnet, bestpath=1)
        self.step.genInfo(best_path)

        matched_str = "from %s" % self.ecve_lan0 if self.as_path[1] < self.as_path[2] else self.ecve_vn30
        self.step.genStep("Lower AS-Path: %d, Expected: %s" % (min(self.as_path[1],self.as_path[2]), matched_str))
        assert_true(matched_str in best_path)

    def test_DHRMTransitASPathFollowedBGPPathSelection(self):
        self.systemVxoaBGPPhaseTwoTemp()