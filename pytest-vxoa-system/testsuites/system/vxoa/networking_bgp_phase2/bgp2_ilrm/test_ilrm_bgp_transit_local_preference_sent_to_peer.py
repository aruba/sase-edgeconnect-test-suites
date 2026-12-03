import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_transit,
    pytest.mark.TestILRMTransitLocalPrefSentToPeer
]
class TestILRMTransitLocalPrefSentToPeer(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29708: ILRM 4 Port, BGP-Branch-Transit, configured Local pref should be sent to peer

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecva']
        # VRs
        self.vr_names = ['sqabgp3-VR3', 'sqabgp3-VR4']
        # config VR3, VR4 as iBGP
        self.nbr_asn[3] = self.bgp_asn[0]
        self.nbr_asn[4] = self.bgp_asn[0]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[0], self.router_id[0], self.bgp_redistribute],
                'neighbor': [
                    [self.vr3_g1, self.nbr_asn[3], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     0, self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr4_g1, self.nbr_asn[4], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     0, self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[0]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[3],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[3],
                'metric': self.vr_bgp_med[3],
                'neighbor': [
                    [self.ecva_lan0, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[3]
            },
            '1': {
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
        self.bgp_pref_new = random.sample(range(0, 4294967295 + 1), 2)

    def verifyBGPAdvertise(self):
        self.step.genStep("Configured Local_Pref sent to the peer, by default and for Zero => value 100 is sent")
        ret_1 = verifySPAdvLocalPref(self.vrs[0]['vr_sess'], self.ecva_lan0, self.bgp_pref[0])
        assert_true(ret_1)
        ret_2 = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecva_lan1, self.bgp_pref[0])
        assert_true(ret_2)

    def modifyBGPConfig(self):
        self.step.genStep("Any valid local_pref should be forwarded to iBGP peer and should affect inbound traffic")
        self.spsessions[0].execute("bgp neighbor %s local-preference %s" % (self.vr3_g1, self.bgp_pref_new[0]))
        self.spsessions[0].execute("bgp neighbor %s disable" % self.vr3_g1)
        time.sleep(10)
        self.spsessions[0].execute("bgp neighbor %s enable" % self.vr3_g1)
        time.sleep(10)
        self.spsessions[0].execute("bgp neighbor %s local-preference %s" % (self.vr4_g1, self.bgp_pref_new[1]))
        self.spsessions[0].execute("bgp neighbor %s disable" % self.vr4_g1)
        time.sleep(10)
        self.spsessions[0].execute("bgp neighbor %s enable" % self.vr4_g1)
        time.sleep(10)

        self.exchangeWaitTime()

    def verifyBGPBehavior(self):
        self.step.genStep("Any valid local_pref should be forwarded to iBGP peers and should affect inbound traffic")
        ret_1 = verifySPAdvLocalPref(self.vrs[0]['vr_sess'], self.ecva_lan0, self.bgp_pref_new[0])
        assert_true(ret_1)
        ret_2 = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecva_lan1, self.bgp_pref_new[1])
        assert_true(ret_2)

    def test_ILRMTransitLocalPrefSentToPeer(self):
        self.systemVxoaBGPPhaseTwoTemp()