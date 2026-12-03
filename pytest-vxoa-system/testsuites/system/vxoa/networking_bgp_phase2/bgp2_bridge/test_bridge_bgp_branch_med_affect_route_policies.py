import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge_common,
    pytest.mark.bgp2_bridge_branch,
    pytest.mark.bgp2_bridge_med,
    pytest.mark.TestBridgeBranchMEDAffectRoutePolicies
]
class TestBridgeBranchMEDAffectRoutePolicies(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-30078: Bridge 4 Port, BGP-Branch, route policies effected by MED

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
                    [self.vr12_g2, self.nbr_asn[12], 'enable', self.bgp_med[1], self.bgp_br, self.bgp_map[0],
                     self.bgp_pwd, 'enable', self.bgp_pref[0], self.as_path[0], self.sp_bgp_ka, self.sp_bgp_ht],
                    [self.vr13_g2, self.nbr_asn[13], 'enable', self.bgp_med[2], self.bgp_br, self.bgp_map[0],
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


    def verifyBGPAdvertise(self):
        self.step.genStep("MED is honored for inbound routes and outbound routes")

        self.step.genStep("Inbound MED")
        # self.spsessions[0].execute('bgp neighbor %s inbound-med %s' % (self.vr12_g2, self.bgp_inbound_med[1]))
        # self.spsessions[0].execute('bgp neighbor %s inbound-med %s' % (self.vr13_g2, self.bgp_inbound_med[2]))
        self.BGPCli.configBGPPeerInputMetric(0, self.spsessions[0], self.vr12_g2, self.bgp_inbound_med[1])
        time.sleep(20)
        self.BGPCli.configBGPPeerInputMetric(0, self.spsessions[0], self.vr13_g2, self.bgp_inbound_med[2])
        time.sleep(20)
        ret1 = self.BGPCli.getBGPNBRInboundMED(self.spsessions[0], self.vr12_g2, self.bgp_on_vr['0']['subnet'])
        assert_equal(ret1, self.bgp_inbound_med[1])
        ret2 = self.BGPCli.getBGPNBRInboundMED(self.spsessions[0], self.vr13_g2, self.bgp_on_vr['1']['subnet'])
        assert_equal(ret2, self.bgp_inbound_med[2])
        # self.spsessions[0].execute('bgp neighbor %s inbound-med %s' % (self.vr12_g2, 0))
        # self.spsessions[0].execute('bgp neighbor %s inbound-med %s' % (self.vr13_g2, 0))
        self.BGPCli.configBGPPeerInputMetric(0, self.spsessions[0], self.vr12_g2, 0)
        time.sleep(20)
        self.BGPCli.configBGPPeerInputMetric(0, self.spsessions[0], self.vr13_g2, 0)
        time.sleep(20)

        self.step.genStep("Outbound MED")
        ret1 = getMEDAdvertisedToNeighbor(self.vrs[0]['vr_sess'], self.ecvf_bvi0)
        assert_equal(ret1, self.bgp_med[1])
        ret2 = getMEDAdvertisedToNeighbor(self.vrs[1]['vr_sess'], self.ecvf_bvi1)
        assert_equal(ret2, self.bgp_med[2])

    def test_BridgeBranchMEDAffectRoutePolicies(self):
        self.systemVxoaBGPPhaseTwoTemp()