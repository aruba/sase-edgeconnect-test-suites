import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_transit,
    pytest.mark.TestILRMTransitLocalPrefValidRange
]
class TestILRMTransitLocalPrefValidRange(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29710: ILRM 4 Port, BGP-Branch-Transit, Local preference, Play with values

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvc', 'sqabgp3-ecvd']
        # VRs
        self.vr_names = ['sqabgp3-VR9']
        # config VR9 as iBGP
        self.bgp_asn[2] = self.nbr_asn[9]
        self.bgp_asn[3] = self.nbr_asn[9]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[2], self.router_id[2], self.bgp_redistribute],
                'neighbor': [
                    [self.vr9_g1, self.nbr_asn[9], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[1], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[0]
            },
            '1': {
                'config': [self.bgp_enable, self.bgp_asn[3], self.router_id[3], self.bgp_redistribute],
                'neighbor': [
                    [self.vr9_g1, self.nbr_asn[9], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[2], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
                ],
                'subnet': self.user_subnet_on_sp[0]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[9],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[9],
                'metric': self.vr_bgp_med[9],
                'neighbor': [
                    [self.ecvc_lan0, self.bgp_asn[2], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0],
                    [self.ecvd_lan0, self.bgp_asn[3], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[9]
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
        ret_1 = verifySPAdvLocalPref(self.vrs[0]['vr_sess'], self.ecvc_lan0, self.bgp_pref[1])
        assert_true(ret_1)
        ret_2 = verifySPAdvLocalPref(self.vrs[0]['vr_sess'], self.ecvd_lan0, self.bgp_pref[2])
        assert_true(ret_2)

    def verifyBGPBehavior(self):
        self.step.genStep("Try play with invalid local_pref")
        for pref in self.invalid_pref:
            ret = self.spsessions[0].execute("bgp neighbor {} local-preference {}".format(self.vr9_g1, pref[0]))
            assert_true(pref[1].strip() in ret.strip())
            time.sleep(5)

        # run an empty cmd to clear cli temp output
        self.spsessions[0].execute("")
        self.spsessions[0].execute("")
        self.spsessions[0].execute("")

        self.step.genStep("Try play with valid local_pref")
        cmd = "bgp neighbor {} local-preference {}".format(self.vr9_g1, self.bgp_pref[0])
        ret = self.spsessions[0].execute(cmd)
        assert_true(ret.strip() == cmd.strip() or ret.strip() == "")

    def test_ILRMTransitLocalPrefValidRange(self):
        self.systemVxoaBGPPhaseTwoTemp()