import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_transit,
    pytest.mark.TestDHRMTransitASPathInfluenceInboundTraffic
]
class TestDHRMTransitASPathInfluenceInboundTraffic(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30003: DHRM, BGP-Branch-Transit, AS-Path should influence inbound traffic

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

    def verifyBGPAdvertise(self):
        self.step.genStep("For iBGP AS-Path should not be appended")
        ret1 = verifyASPrependCount(self.vrs[0]['vr_sess'], self.ecve_wan0, self.bgp_asn[4], self.as_path[0], 'iBGP')
        assert_true(ret1)
        self.step.genStep("For eBGP AS-Path should be appended")
        ret2 = verifyASPrependCount(self.vrs[1]['vr_sess'], self.ecve_lan0, self.bgp_asn[4], self.as_path[1], 'eBGP')
        assert_true(ret2)
        ret3 = verifyASPrependCount(self.vrs[1]['vr_sess'], self.ecve_vn30, self.bgp_asn[4], self.as_path[2], 'eBGP')
        assert_true(ret3)

        self.step.genStep("And Lower AS count should be preferred")
        user_subnet = self.bgp_on_sp['0']['subnet'][0]
        as_path_best = getVRSpecifyRoute(self.vrs[1]['vr_sess'], user_subnet, bestpath=1)
        if self.as_path[1] <= self.as_path[2]:
            self.step.genInfo("AS-Path: %s, Neighbor: %s" % (self.as_path[1], self.ecve_lan0))
            assert_true(self.ecve_lan0 in as_path_best)
        else:
            self.step.genInfo("AS-Path: %s, Neighbor: %s" % (self.as_path[2], self.ecve_vn30))
            assert_true(self.ecve_vn30 in as_path_best)

    def test_DHRMTransitASPathInfluenceInboundTraffic(self):
        self.systemVxoaBGPPhaseTwoTemp()