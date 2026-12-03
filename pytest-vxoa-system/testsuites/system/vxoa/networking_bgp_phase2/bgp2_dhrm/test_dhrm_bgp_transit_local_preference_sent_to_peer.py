import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_transit,
    pytest.mark.TestDHRMTransitLocalPrefSentToPeer
]
class TestDHRMTransitLocalPrefSentToPeer(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29786: DHRM, BGP-Branch-Transit, configured Local pref should be sent to peer

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecve']
        # VRs
        self.vr_names = ['sqabgp3-VR10', 'sqabgp3-VR11']
        # config VR11 as iBGP
        self.nbr_asn[11] = self.bgp_asn[4]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[4], self.router_id[4], self.bgp_redistribute],
                'neighbor': [
                    [self.vr10_g2, self.nbr_asn[10], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_g2, self.nbr_asn[11], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[1], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_v3, self.nbr_asn[11], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[2], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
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
        self.bgp_pref_new = random.sample(range(0, 4294967295 + 1), 2)

    def verifyBGPAdvertise(self):
        self.step.genStep("Configured Local_Pref sent to the peer, by default and for Zero => value 100 is sent")
        ret_1 = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecve_lan0, self.bgp_pref[0])
        assert_true(ret_1)
        ret_2 = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecve_vn30, self.bgp_pref[0])
        assert_true(ret_2)

    def modifyBGPConfig(self):
        self.step.genStep("Any valid local_pref should be forwarded to iBGP peers and should affect inbound traffic")
        self.spsessions[0].execute("bgp neighbor %s local-preference %s" % (self.vr11_g2, self.bgp_pref_new[0]))
        self.spsessions[0].execute("bgp neighbor %s disable" % self.vr11_g2)
        time.sleep(10)
        self.spsessions[0].execute("bgp neighbor %s enable" % self.vr11_g2)

        self.spsessions[0].execute("bgp neighbor %s local-preference %s" % (self.vr11_v3, self.bgp_pref_new[1]))
        self.spsessions[0].execute("bgp neighbor %s disable" % self.vr11_v3)
        time.sleep(10)
        self.spsessions[0].execute("bgp neighbor %s enable" % self.vr11_v3)

        self.step.genStep("Sleep 30 seconds for BGP session flap")
        time.sleep(30)

    def verifyBGPBehavior(self):
        self.step.genStep("Any valid local_pref should be forwarded to iBGP peers and should affect inbound traffic")
        ret_1 = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecve_lan0, self.bgp_pref_new[0])
        assert_true(ret_1)
        ret_2 = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecve_vn30, self.bgp_pref_new[1])
        assert_true(ret_2)

    def test_DHRMTransitLocalPrefSentToPeer(self):
        self.systemVxoaBGPPhaseTwoTemp()
