import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_dhrm_common,
    pytest.mark.bgp2_dhrm_transit,
    pytest.mark.TestDHRMTransitASPathValidRange
]
class TestDHRMTransitASPathValidRange(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30008: DHRM, BGP-Branch-Transit, As-Path, Play with values

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecve']
        # VRs
        self.vr_names = ['sqabgp3-VR10', 'sqabgp3-VR11']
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
        # Test Invalid Local Preference
        self.invalid_as_path = [
            ["-1", 'Value must be a number between 0 and 10'],
            ["11", 'Bad value "11".  Value must be between 0 and 10'],
            [" ", "Incomplete command"],
            ["?", "<0-10>                <Neighbor's local AS prepend count>"]
        ]
        # not support 821x
        self.support_821x = False

    def verifyBGPBehavior(self):
        self.step.genStep("Try play with invalid AS Prepend Count")
        for aspath in self.invalid_as_path:
            ret = self.spsessions[0].execute("bgp neighbor {} as-prepend {}".format(self.vr10_g2, aspath[0]))
            assert_true(aspath[1].strip() in ret.strip())
            time.sleep(5)

        # run an empty cmd to clear cli temp output
        self.spsessions[0].execute("")

        self.step.genStep("Try play with valid AS Prepend Count 0 - 10")
        self.as_path_new = random.sample(list(range(0, 11)), 1)
        cmd = "bgp neighbor {} as-prepend {}".format(self.vr10_g2, self.as_path_new[0])
        ret = self.spsessions[0].execute(cmd)
        assert_true(ret.strip() == cmd.strip() or ret.strip() == "")
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)
        res = verifyASPrependCount(self.vrs[0]['vr_sess'], self.ecve_wan0, self.bgp_asn[4], self.as_path_new[0], 'eBGP')
        assert_true(res)

    def test_DHRMTransitASPathValidRange(self):
        self.systemVxoaBGPPhaseTwoTemp()