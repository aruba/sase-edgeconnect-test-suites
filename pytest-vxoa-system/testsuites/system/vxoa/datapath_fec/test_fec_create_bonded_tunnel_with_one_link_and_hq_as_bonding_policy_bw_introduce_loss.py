import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_fec,
    pytest.mark.datapath_fec_common,
    pytest.mark.test_fec_create_bonded_tunnel_with_one_link_and_hq_as_bonding_policy_bw_introduce_loss
]
class TestCreateBondedTunnelWithOneLinkAndHQAsBondingPolicyBWIntroduceLoss(SystemVxoaFECTemp,TestCase):
    """
    VXOA-45969:CABT with single link with HQ BP. Utilize the link bandwidth completely and introduce loss in the link.
    Verify FEC ratio (cur) is between 1:40 and 1:5 and Fec on (cur) is auto using command "show int tunnel <BT> configured"; Verify live view charts
    author: Roxanne
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name = "one_link"
        self.delay_jitter_loss = "0 0 0.5"
        self.ratio_low = 8
        self.ratio_high = 40
        self.beyond81911 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0366')))
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')
        if self.beyond831:
            self.tunnel_config = ['auto', 'yes', '1:5']
        else:
            self.tunnel_config = ['enable', 'yes', '1:5']
        self.max_bw = int(applianceGet(RestURL.SCALARS)['maxWanBandwidth']) / 1000

    def sendIperfTraffic(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 600 -b %sM -l 8K -u -p 2481 &' % (self.tb_para['TG2_DPIP'], self.max_bw))
        #self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 600 -b 50M -l 8K -u -p 2481 &' % self.tb_para['TG2_DPIP'])

    def test_fec_create_bonded_tunnel_with_one_link_and_hq_as_bonding_policy_bw_introduce_loss(self):
        self.systemVxoaFECTemp()