import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_branch,
    pytest.mark.TestILRMBranchMEDFollowedBGPPathSelection
]
class TestILRMBranchMEDFollowedBGPPathSelection(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30067: ILRM 4 Port, BGP-Branch, MED bgp path selection algorithm should be followed

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvc', 'sqabgp3-ecvd']
        # VRs
        self.vr_names = ['sqabgp3-VR7']
        # config VR7 as iBGP
        self.bgp_asn[3] = self.bgp_asn[2]
        self.nbr_asn[7] = self.bgp_asn[2]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[2], self.router_id[2], self.bgp_redistribute],
                'neighbor': [
                    [self.vr7_g2, self.nbr_asn[7], 'enable', self.bgp_med[2], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[2]
            },
            '1': {
                'config': [self.bgp_enable, self.bgp_asn[3], self.router_id[3], self.bgp_redistribute],
                'neighbor': [
                    [self.vr7_g2, self.nbr_asn[7], 'enable', self.bgp_med[3], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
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
            }
        }

    def verifyBGPAdvertise(self):
        self.step.genStep("MED value should be sent to peer")
        ret1 = getMEDAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.ecvc_wan0)
        assert_equal(ret1, self.bgp_med[2])
        ret2 = getMEDAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.ecvd_wan0)
        assert_equal(ret2, self.bgp_med[3])

        self.step.genStep("And Lower MED should be preferred")
        med_best = getVRSpecifyRoute(self.vrs[0]['vr_sess'], self.bgp_on_sp['0']['subnet'][0], bestpath=1)
        if self.bgp_med[2] <= self.bgp_med[3]:
            self.step.genInfo("MED: %s, NBR NEXT-HOP: %s" % (self.bgp_med[2], self.ecvc_wan0))
            assert_true(self.ecvc_wan0 in med_best)
        else:
            self.step.genInfo("MED: %s, NBR NEXT-HOP: %s" % (self.bgp_med[3], self.ecvd_wan0))
            assert_true(self.ecvd_wan0 in med_best)

    def test_ILRMBranchMEDFollowedBGPPathSelection(self):
        self.systemVxoaBGPPhaseTwoTemp()