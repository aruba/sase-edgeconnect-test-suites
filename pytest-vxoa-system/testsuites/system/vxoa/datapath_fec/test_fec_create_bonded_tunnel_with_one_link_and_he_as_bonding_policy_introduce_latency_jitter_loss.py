import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_fec,
    pytest.mark.datapath_fec_common,
    pytest.mark.test_create_bonded_tunnel_with_one_link_and_he_as_bonding_policy_introduce_latency_jitter_loss
]
class TestCreateBondedTunnelWithOneLinkAndHEAsBondingPolicyIntroduceLatencyJitterLoss(SystemVxoaFECTemp,TestCase):
    """
    VXOA-45997:CABT with one link and HE as BP. Verify tunnel with "show int tunnel <BT> configured"
    Introduce loss latency and jitter in the link and check he Fec ratio (cur) should be 0 and Fec on (cur) should be no. Verify live view
    author: Roxanne
    """

    def init(self):
        self.bonding_policy = 4
        self.overlay_name = "one_link"
        self.delay_jitter_loss = "100 50 5"
        self.ratio_low = 2000
        self.ratio_high = 6000
        # <redacted-ip> OHEAD_WTX_BYTES: 100(5000-6000);  8.1.8 OHEAD_WTX_BYTES: 120(4000-5000); 8.1.9 OHEAD_WTX_BYTES: 200(2000-3000)
        self.beyond81911 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0366')))
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')
        if self.beyond831:
            self.tunnel_config = ['no', 'no', '1:0']
        else:
            self.tunnel_config = ['enable', 'no', '1:10']

    def test_create_bonded_tunnel_with_one_link_and_he_as_bonding_policy_introduce_latency_jitter_loss(self):
        self.systemVxoaFECTemp()