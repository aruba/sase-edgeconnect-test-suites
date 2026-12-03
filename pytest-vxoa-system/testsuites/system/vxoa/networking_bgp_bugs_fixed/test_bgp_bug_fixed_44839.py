import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase2,
    pytest.mark.bgp2_bridge,
    pytest.mark.bgp_bug_fixed,
    pytest.mark.Test_BGP_Bug_Fixed_44839
]
class Test_BGP_Bug_Fixed_44839(SystemVxoaBGPPhaseTwoTemp, TestCase):
    """
    VXOA-44914: When the Input Metric for a BGP neighbor is removed,
                route metrics do not revert to their advertised value
    author: jhuang
    """
    def init(self):
        # SPs
        self.sp_names = ['sqabgp3-ecvf']
        # VRs
        self.vr_names = ['sqabgp3-VR12']
        self.bgp_on_sp = {
            '0': {
                'config': [self.bgp_enable, self.bgp_asn[5], self.router_id[5], self.bgp_redistribute],
                'neighbor': [
                    [self.vr12_g2, self.nbr_asn[12], 'enable', 0, self.bgp_br, self.bgp_map[0], self.bgp_pwd, 'enable',
                     self.bgp_pref[0], self.as_path[1], self.sp_bgp_ka, self.sp_bgp_ht]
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
            }
        }
        self.input_metric = [80, 0]

    def verifyBGPBehavior(self):
        self.step.genStep("Verify the Metric of BGP-Learned routes should be %s" % self.vr_bgp_med[12])
        metric = self.BGPCli.getBGPRoutesInputMetric(self.spsessions[0], self.vr12_g2, self.user_subnet_on_vr[12][0])
        assert_equal(metric, self.vr_bgp_med[12])

        self.step.genStep("Set Input Metric to be %s" % self.input_metric[0])
        self.BGPCli.configBGPPeerInputMetric(0, self.spsessions[0], self.vr12_g2, self.input_metric[0])
        self.step.genStep("Admin Down and Admin Up BGP Peer")
        self.BGPCli.flapBGPPeerConnection(self.spsessions[0], self.vr12_g2)
        self.step.genStep("Sleep 30 seconds for BGP session flap")
        time.sleep(30)
        self.step.genStep("Verify the Metric of BGP-Learned routes should be %s" % self.input_metric[0])
        metric = self.BGPCli.getBGPRoutesInputMetric(self.spsessions[0], self.vr12_g2, self.user_subnet_on_vr[12][0])
        assert_equal(metric, self.input_metric[0])

        self.step.genStep("Set Input Metric to be %s" % self.input_metric[1])
        self.BGPCli.configBGPPeerInputMetric(0, self.spsessions[0], self.vr12_g2, self.input_metric[1])
        self.step.genStep("Admin Down and Admin Up BGP Peer")
        self.BGPCli.flapBGPPeerConnection(self.spsessions[0], self.vr12_g2)
        self.step.genStep("Sleep 30 seconds for BGP session flap")
        time.sleep(30)
        self.step.genStep("Verify the Metric of BGP-Learned routes should be %s" % self.input_metric[1])
        metric = self.BGPCli.getBGPRoutesInputMetric(self.spsessions[0], self.vr12_g2, self.user_subnet_on_vr[12][0])
        assert_equal(metric, self.vr_bgp_med[12])

    def test_BGP_Bug_Fixed_44839(self):
        self.systemVxoaBGPPhaseTwoTemp()