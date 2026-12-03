import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_transit,
    pytest.mark.TestILRMTransitASPathAdvertiseToIBGPPeer
]
class TestILRMTransitASPathAdvertiseToIBGPPeer(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29938: ILRM 4 Port, BGP-Branch-Transit, AS-Path advertise to ibgp peer

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecva']
        # VRs
        self.vr_names = ['sqabgp3-VR1']
        # config VR9 as iBGP
        self.nbr_asn[1] = self.bgp_asn[0]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[0], self.router_id[0], self.bgp_redistribute],
                'neighbor': [
                    [self.vr1_g2, self.nbr_asn[1], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[1], self.sp_bgp_ka, self.sp_bgp_ht]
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
            }
        }

    def verifyBGPAdvertise(self):
        self.step.genStep("Establish iBGP peer and advertise AS Prepend Count, AS path not honored for iBGP peers")
        ret1 = verifyASPrependCount(self.vrs[0]['vr_sess'], self.ecva_wan0, self.bgp_asn[0], self.as_path[1], 'iBGP')
        assert_true(ret1)

    def test_ILRMTransitASPathAdvertiseToIBGPPeer(self):
        self.systemVxoaBGPPhaseTwoTemp()