import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge_common,
    pytest.mark.bgp2_bridge_transit,
    pytest.mark.TestBridgeTransitLocalPrefValidRange
]
class TestBridgeTransitLocalPrefValidRange(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29749: Bridge 4 Port, BGP-Branch-Transit, Local preference, Play with values

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvf']
        # VRs
        self.vr_names = ['sqabgp3-VR12', 'sqabgp3-VR13']
        # config VRs as iBGP
        self.nbr_asn[12] = self.bgp_asn[5]
        self.nbr_asn[13] = self.bgp_asn[5]
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[5], self.router_id[5], self.bgp_redistribute],
                'neighbor': [
                    [self.vr12_g2, self.nbr_asn[12], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[1], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr13_g2, self.nbr_asn[13], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[2], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                ],
                'subnet': self.user_subnet_on_sp[5]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': self.nbr_asn[12],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[12],
                'metric': self.vr_bgp_med[12],
                'neighbor': [
                    [self.ecvf_bvi0, self.bgp_asn[5], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[12]
            },
            '1': {
                'asn': self.nbr_asn[13],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[13],
                'metric': self.vr_bgp_med[13],
                'neighbor': [
                    [self.ecvf_bvi1, self.bgp_asn[5], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[13]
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
        ret_1 = verifySPAdvLocalPref(self.vrs[0]['vr_sess'], self.ecvf_bvi0, self.bgp_pref[1])
        assert_true(ret_1)
        ret_2 = verifySPAdvLocalPref(self.vrs[1]['vr_sess'], self.ecvf_bvi1, self.bgp_pref[2])
        assert_true(ret_2)

    def verifyBGPBehavior(self):
        self.step.genStep("Try play with invalid local_pref")
        for pref in self.invalid_pref:
            ret = self.spsessions[0].execute("bgp neighbor {} local-preference {}".format(self.vr13_g2, pref[0]))
            assert_true(pref[1].strip() in ret.strip())
            time.sleep(5)

        # run an empty cmd to clear cli temp output
        self.spsessions[0].execute(" ")

        self.step.genStep("Try play with valid local_pref")
        cmd = "bgp neighbor {} local-preference {}".format(self.vr13_g2, self.bgp_pref[3])
        ret = self.spsessions[0].execute(cmd)
        assert_true(ret.strip() == cmd.strip() or ret.strip() == "")

    def test_BridgeTransitLocalPrefValidRange(self):
        self.systemVxoaBGPPhaseTwoTemp()