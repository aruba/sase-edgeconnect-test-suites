import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp_phase2_mini,
    pytest.mark.bgp2_dhrm_branch,
    pytest.mark.TestDHRMBranchMEDFollowedBGPPathSelection
]
class TestDHRMBranchMEDFollowedBGPPathSelection(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30093: DHRM, BGP-Branch, MED bgp path selection algorithm should be followed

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
                    [self.vr10_g2, self.nbr_asn[10], 'enable', self.bgp_med[0], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_g2, self.nbr_asn[11], 'enable', self.bgp_med[1], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_v3, self.nbr_asn[11], 'enable', self.bgp_med[2], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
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

    def verifyBGPAdvertise(self):
        self.step.genStep("BGP path selection algorithm should be honored: Lower MED should be preferred")

        ret1 = getMEDAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.ecve_wan0)
        assert_equal(ret1, self.bgp_med[0])

        ret2 = getMEDAdvertisedToNeighbor(self.vrs[1]['vr_sess'], self.ecve_lan0)
        assert_equal(ret2, self.bgp_med[1])

        ret3 = getMEDAdvertisedToNeighbor(self.vrs[1]['vr_sess'], self.ecve_vn30)
        assert_equal(ret3, self.bgp_med[2])

        self.step.genStep("And Lower MED should be preferred")
        med_best = getVRSpecifyRoute(self.vrs[1]['vr_sess'], self.bgp_on_sp['0']['subnet'][0], bestpath=1)
        if self.bgp_med[1] <= self.bgp_med[2]:
            self.step.genInfo("MED: %s, NBR NEXT-HOP: %s" % (self.bgp_med[1], self.ecve_lan0))
            assert_true(self.ecve_lan0 in med_best)
        else:
            self.step.genInfo("MED: %s, NBR NEXT-HOP: %s" % (self.bgp_med[2], self.ecve_vn30))
            assert_true(self.ecve_vn30 in med_best)

    def test_DHRMBranchMEDFollowedBGPPathSelection(self):
        self.systemVxoaBGPPhaseTwoTemp()