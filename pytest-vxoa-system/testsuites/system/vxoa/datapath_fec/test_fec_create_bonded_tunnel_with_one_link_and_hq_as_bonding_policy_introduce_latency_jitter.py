import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_fec,
    pytest.mark.datapath_fec_common,
    pytest.mark.test_fec_create_bonded_tunnel_with_one_link_and_hq_as_bonding_policy_introduce_latency_jitter
]
class TestCreateBondedTunnelWithOneLinkAndHQAsBondingPolicyIntroduceLatencyJitter(SystemVxoaFECTemp,TestCase):
    """
    VXOA-45971:CABT with one link and HQ as BP. Verify tunnel with "show int tunnel <BT> configured"
    With latency of 100ms and jitter of 50ms the Fec ratio (cur) should vary be 1:5 and Fec on (cur) should be yes
    author: Roxanne
    """

    def init(self):
        self.bonding_policy = 2
        self.overlay_name = "one_link"
        self.delay_jitter_loss = "100 50 0"
        self.ratio_low = 8
        self.ratio_high = 40
        self.beyond81911 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0366')))
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')
        if self.beyond831:
            self.tunnel_config = ['auto', 'yes', '1:5']
        else:
            self.tunnel_config = ['enable', 'yes', '1:5']

    def test_fec_create_bonded_tunnel_with_one_link_and_hq_as_bonding_policy_introduce_latency_jitter(self):
        self.systemVxoaFECTemp()