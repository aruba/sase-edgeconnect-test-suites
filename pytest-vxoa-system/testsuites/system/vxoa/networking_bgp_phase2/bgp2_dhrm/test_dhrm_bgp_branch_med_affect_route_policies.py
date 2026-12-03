import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_branch,
    pytest.mark.TestDHRMBranchMEDAffectRoutePolicies
]
class TestDHRMBranchMEDAffectRoutePolicies(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30091: DHRM, BGP-Branch, route policies effected by MED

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
        self.step.genStep("MED is honored for inbound routes and outbound routes")
        # self.step.genStep("Inbound MED")
        # ret1 = self.BGPCli.getBGPNBRInboundMED(self.spsessions[0], self.vr10_g2, self.bgp_on_vr['0']['subnet'])
        # assert_equal(ret1, self.vr_bgp_med[10])
        # ret2 = self.BGPCli.getBGPNBRInboundMED(self.spsessions[0], self.vr11_g2, self.bgp_on_vr['1']['subnet'])
        # assert_equal(ret2, self.vr_bgp_med[11])
        # ret3 = self.BGPCli.getBGPNBRInboundMED(self.spsessions[0], self.vr11_v3, self.bgp_on_vr['1']['subnet'])
        # assert_equal(ret3, self.vr_bgp_med[11])
        self.step.genStep("Outbound MED")
        ret1 = getMEDAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.ecve_wan0)
        assert_equal(ret1, self.bgp_med[0])
        ret2 = getMEDAdvertisedToNeighbor(self.vrs[1]['vr_sess'], self.ecve_lan0)
        assert_equal(ret2, self.bgp_med[1])
        ret3 = getMEDAdvertisedToNeighbor(self.vrs[1]['vr_sess'], self.ecve_vn30)
        assert_equal(ret3, self.bgp_med[2])

    def test_DHRMBranchMEDAffectRoutePolicies(self):
        self.systemVxoaBGPPhaseTwoTemp()