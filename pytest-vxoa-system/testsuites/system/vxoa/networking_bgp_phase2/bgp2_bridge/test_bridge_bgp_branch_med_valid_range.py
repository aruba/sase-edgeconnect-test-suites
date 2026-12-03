import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge_common,
    pytest.mark.bgp2_bridge_branch,
    pytest.mark.bgp2_bridge_med,
    pytest.mark.TestBridgeBranchMEDValidRange
]
class TestBridgeBranchMEDValidRange(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30081: Bridge 4 Port, BGP-Branch, MED play with values

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvf']
        # VRs
        self.vr_names = ['sqabgp3-VR12', 'sqabgp3-VR13']
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[5], self.router_id[5], self.bgp_redistribute],
                'neighbor': [
                    [self.vr12_g2, self.nbr_asn[12], 'enable', self.bgp_med[0], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr13_g2, self.nbr_asn[13], 'enable', self.bgp_med[1], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht]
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
        self.invalid_med = [
            ["-1", 'Value must be an integer between 0 and 4294967295'],
            ["4294967296", 'Value must be an integer between 0 and 4294967295'],
            [" ", "Incomplete command"],
            ["?", "Configure the MED value of the BGP neighbor <MED to advertise to the neighbor>"]
        ]
        self.bgp_med_new = random.sample(range(1, 999999999 + 1), 1)
        # not support 821x
        self.support_821x = False

    def verifyBGPBehavior(self):
        self.step.genStep("Try play with invalid MED")
        med_key = self.BGPCli.getBGPRelatedCLIKeywords(self.spsessions[0], 'med')
        for med in self.invalid_med:
            ret = self.spsessions[0].execute("bgp neighbor {} {} {}".format(self.vr12_g2, med_key, med[0]))
            assert_true(med[1].strip() in ret.strip())
            time.sleep(5)

        # run an empty cmd to clear cli temp output
        self.spsessions[0].execute("")

        self.step.genStep("Try play with valid MED: %s" % self.bgp_med_new[0])
        cmd = "bgp neighbor {} {} {}".format(self.vr12_g2, med_key, self.bgp_med_new[0])
        ret = self.spsessions[0].execute(cmd)
        self.step.genStep("New MED should be set without error")
        assert_true(ret.strip() == cmd.strip() or ret.strip() == "")
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)
        ret1 = getMEDAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.ecvf_bvi0)
        self.step.genStep("New MED should be sent to peer")
        assert_equal(ret1, self.bgp_med_new[0])

    def test_BridgeBranchMEDValidRange(self):
        self.systemVxoaBGPPhaseTwoTemp()