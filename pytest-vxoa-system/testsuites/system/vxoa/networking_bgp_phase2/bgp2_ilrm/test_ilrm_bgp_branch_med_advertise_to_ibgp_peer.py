import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_branch,
    pytest.mark.TestILRMBranchMEDAdvertiseToIBGPPeer
]
class TestILRMBranchMEDAdvertiseToIBGPPeer(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30071: ILRM 4 Port, BGP-Branch, MED forward metric to ibgp peer

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecva']
        # VRs
        self.vr_names = ['sqabgp3-VR1', 'sqabgp3-VR2', 'sqabgp3-VR3', 'sqabgp3-VR4']
        # config VR4 as iBGP
        self.nbr_asn[4] = self.bgp_asn[0]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[0], self.router_id[0], self.bgp_redistribute],
                'neighbor': [
                    [self.vr1_g2, self.nbr_asn[1], 'enable', self.bgp_med[0], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr2_g2, self.nbr_asn[2], 'enable', self.bgp_med[1], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr3_g1, self.nbr_asn[3], 'enable', self.bgp_med[2], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr4_g1, self.nbr_asn[4], 'enable', self.bgp_med[3], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[0]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[1],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[1],
                'metric': self.vr_bgp_med[1],
                'neighbor': [
                    [self.ecva_wan0, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[1]
            },
            '1': {
                'asn': self.nbr_asn[2],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[2],
                'metric': self.vr_bgp_med[2],
                'neighbor': [
                    [self.ecva_wan1, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[2]
            },
            '2': {
                'asn': self.nbr_asn[3],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[3],
                'metric': self.vr_bgp_med[3],
                'neighbor': [
                    [self.ecva_lan0, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[3]
            },
            '3': {
                'asn': self.nbr_asn[4],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[4],
                'metric': self.vr_bgp_med[4],
                'neighbor': [
                    [self.ecva_lan1, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[4]
            }
        }

    def verifyBGPAdvertise(self):
        self.step.genStep("MED value should be sent to peer")
        ret1 = getMEDAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.ecva_wan0)
        assert_equal(ret1, self.bgp_med[0])
        ret2 = getMEDAdvertisedToNeighbor(self.vrs[1]['vr_sess'], self.ecva_wan1)
        assert_equal(ret2, self.bgp_med[1])
        ret3 = getMEDAdvertisedToNeighbor(self.vrs[2]['vr_sess'], self.ecva_lan0)
        assert_equal(ret3, self.bgp_med[2])
        ret4 = getMEDAdvertisedToNeighbor(self.vrs[3]['vr_sess'], self.ecva_lan1)
        assert_equal(ret4, self.bgp_med[3])

    def test_ILRMBranchMEDAdvertiseToIBGPPeer(self):
        self.systemVxoaBGPPhaseTwoTemp()