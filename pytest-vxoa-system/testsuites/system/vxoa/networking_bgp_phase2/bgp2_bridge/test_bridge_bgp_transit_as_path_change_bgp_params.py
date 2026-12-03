import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge_common,
    pytest.mark.bgp2_bridge_transit,
    pytest.mark.TestBridgeTransitASPathChangeBGPParams
]
class TestBridgeTransitASPathChangeBGPParams(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-29975: Bridge 4 Port, BGP-Branch-Transit, AS-Path change bgp configuration parameters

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
                    [self.vr12_g2, self.nbr_asn[12], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[1], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr13_g2, self.nbr_asn[13], 'enable', 0, self.bgp_tr, self.bgp_map[1], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[2], self.sp_bgp_ka, self.sp_bgp_ht],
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
        self.exp_state = ['Admin Down', 'Established']

    def verifyBGPAdvertise(self):
        self.step.genStep("Establish multiple eBGP peers with different AS count, AS-Path should be limited to peer")
        ret1 = verifyASPrependCount(self.vrs[0]['vr_sess'], self.ecvf_bvi0, self.bgp_asn[5], self.as_path[1], 'eBGP')
        assert_true(ret1)
        ret2 = verifyASPrependCount(self.vrs[1]['vr_sess'], self.ecvf_bvi1, self.bgp_asn[5], self.as_path[2], 'eBGP')
        assert_true(ret2)

    def modifyBGPConfig(self):
        for nbr in self.bgp_on_sp['0']['neighbor']:
            self.step.genStep("Admin Down BGP Peer: %s" % nbr[0])
            self.spsessions[0].execute("bgp neighbor %s disable" % nbr[0])

        self.step.genStep("Sleep 30 seconds for BGP session flap")
        time.sleep(30)

        self.step.genStep("Check the behavior based on the changes made")
        self.verifyBGPStatus(0, self.vr12_g2, self.exp_state[0])
        self.verifyBGPStatus(0, self.vr13_g2, self.exp_state[0])

        for nbr in self.bgp_on_sp['0']['neighbor']:
            self.step.genStep("Admin Up BGP Peer: %s" % nbr[0])
            self.spsessions[0].execute("bgp neighbor %s enable" % nbr[0])

        self.step.genStep("Sleep 30 seconds for BGP session flap")
        time.sleep(30)

        self.step.genStep("Check the behavior based on the changes made")
        self.verifyBGPStatus(0, self.vr12_g2, self.exp_state[1])
        self.verifyBGPStatus(0, self.vr13_g2, self.exp_state[1])

    def test_BridgeTransitASPathChangeBGPParams(self):
        self.systemVxoaBGPPhaseTwoTemp()