import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_transit,
    pytest.mark.TestDHRMTransitLocalPrefValidRange
]
class TestDHRMTransitLocalPrefValidRange(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29788: DHRM, BGP-Branch-Transit, Local preference, Play with values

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
                    [self.vr10_g2, self.nbr_asn[10], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd,
                     'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_g2, self.nbr_asn[11], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd,
                     'enable', self.bgp_pref[1], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr11_v3, self.nbr_asn[11], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd,
                     'enable', self.bgp_pref[2], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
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
                    [self.ecve_lan0, self.bgp_asn[4], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht,
                     self.vr_bgp_weight[0]],
                    [self.ecve_vn30, self.bgp_asn[4], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht,
                     self.vr_bgp_weight[1]]
                ],
                'subnet': self.user_subnet_on_vr[11]
            }
        }
        # Test Invalid Local Preference
        self.invalid_pref = [
            ["-1", "Value must be an integer between 0 and 4294967295"],
            ["4294967296", "Value must be an integer between 0 and 4294967295"],
            [" ", "Incomplete command"],
            ["?", "Configure the local preference of the BGP neighbor <1-4294967295>"]
        ]
        # not support 821x
        self.support_821x = False

    def verifyBGPAdvertise(self):
        self.step.genStep("Both cli & webui should be limited to local_pref values between 0 to 4294967295 (2^32 - 1)")
        ret_1 = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecve_lan0, self.bgp_pref[1])
        assert_true(ret_1)
        ret_2 = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecve_vn30, self.bgp_pref[2])
        assert_true(ret_2)

    def verifyBGPBehavior(self):
        self.step.genStep("Try play with invalid local_pref")
        for pref in self.invalid_pref:
            ret = self.spsessions[0].execute("bgp neighbor {} local-preference {}".format(self.vr11_g2, pref[0]))
            assert_true(pref[1].strip() in ret.strip())
            time.sleep(5)

        # run an empty cmd to clear cli temp output
        self.spsessions[0].execute(" ")

        self.step.genStep("Try play with valid local_pref")
        cmd = "bgp neighbor {} local-preference {}".format(self.vr11_g2, self.bgp_pref[0])
        ret = self.spsessions[0].execute(cmd)
        assert_true(ret.strip() == cmd.strip() or ret.strip() == "")

    def test_DHRMTransitLocalPrefValidRange(self):
        self.systemVxoaBGPPhaseTwoTemp()