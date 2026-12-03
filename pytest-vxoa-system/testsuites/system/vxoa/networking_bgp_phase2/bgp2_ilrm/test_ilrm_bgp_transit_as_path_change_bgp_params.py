import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_ilrm_common,
    pytest.mark.bgp2_ilrm_transit,
    pytest.mark.TestILRMTransitASPathChangeBGPParams
]
class TestILRMTransitASPathChangeBGPParams(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29939: ILRM 4 Port, BGP-Branch-Transit, AS-Path change bgp configuration parameters

    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecva']
        # VRs
        self.vr_names = ['sqabgp3-VR1', 'sqabgp3-VR2']
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[0], self.router_id[0], self.bgp_redistribute],
                'neighbor': [
                    [self.vr1_g2, self.nbr_asn[1], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[1], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr2_g2, self.nbr_asn[2], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     100, self.as_path[2], self.sp_bgp_ka, self.sp_bgp_ht]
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
            },
            '1': {
                'asn': self.nbr_asn[2],
                'adv': self.vr_bgp_adv,
                'local_pref': self.vr_bgp_pref[2],
                'metric': self.vr_bgp_med[2],
                'neighbor': [
                    [self.ecva_wan1, self.bgp_asn[0], self.bgp_pwd, self.vr_bgp_ka, self.vr_bgp_ht, 0]
                ],
                'subnet': self.user_subnet_on_vr[2]
            }
        }
        self.exp_state = ['Admin Down', 'Established']

    def verifyBGPAdvertise(self):
        self.step.genStep("Establish multiple eBGP peers with different AS count, AS-Path should be limited to peer")
        ret1 = verifyASPrependCount(self.vrs[0]['vr_sess'], self.ecva_wan0, self.bgp_asn[0], self.as_path[1], 'eBGP')
        assert_true(ret1)
        ret2 = verifyASPrependCount(self.vrs[1]['vr_sess'], self.ecva_wan1, self.bgp_asn[0], self.as_path[2], 'eBGP')
        assert_true(ret2)

    def modifyBGPConfig(self):
        for nbr in self.bgp_on_sp['0']['neighbor']:
            self.step.genStep("Admin Down BGP Peer: %s" % nbr[0])
            self.spsessions[0].execute("bgp neighbor %s disable" % nbr[0])

        self.step.genStep("Sleep 30 seconds for BGP session flap")
        time.sleep(30)

        self.step.genStep("Check the behavior based on the changes made")
        self.verifyBGPStatus(0, self.vr1_g2, self.exp_state[0])
        self.verifyBGPStatus(0, self.vr2_g2, self.exp_state[0])

        for nbr in self.bgp_on_sp['0']['neighbor']:
            self.step.genStep("Admin Up BGP Peer: %s" % nbr[0])
            self.spsessions[0].execute("bgp neighbor %s enable" % nbr[0])

        self.step.genStep("Sleep 30 seconds for BGP session flap")
        time.sleep(30)

        self.step.genStep("Check the behavior based on the changes made")
        self.verifyBGPStatus(0, self.vr1_g2, self.exp_state[1])
        self.verifyBGPStatus(0, self.vr2_g2, self.exp_state[1])

    def test_ILRMTransitASPathChangeBGPParams(self):
        self.systemVxoaBGPPhaseTwoTemp()