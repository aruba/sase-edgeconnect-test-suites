import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_fec,
    pytest.mark.datapath_fec_mini,
    pytest.mark.test_fec_create_bonded_tunnel_with_one_link_and_ha_as_bonding_policy_introduce_loss
]
class TestCreateBondedTunnelWithOneLinkAndHAAsBondingPolicyIntroduceLoss(SystemVxoaFECTemp,TestCase):
    """
    VXOA-45953:CABT with one link and HA as BP. Verify tunnel with "show int tunnel <BT> configured"
    Introduce the from 0.5% to 5% loss in the link and check the curr FEC ratio (cur) in the CLI 1:5 and Fec on (cur) should be yes.
    author: Roxanne
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "one_link"
        self.delay_jitter_loss = "0 0 0.5"
        self.ratio_low = 1
        self.ratio_high = 3
        self.beyond81911 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0366')))
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')
        if self.beyond831:
            self.tunnel_config = ['yes', 'yes', '1:5']
        else:
            self.tunnel_config = ['enable', 'yes', '1:5']

    def test_fec_create_bonded_tunnel_with_one_link_and_ha_as_bonding_policy_introduce_loss(self):
        self.systemVxoaFECTemp()
        #self.old_overhead = self.k_overhead
        # Increase the loss to 1.5%
        self.delay_jitter_loss = "0 0 1.5"
        self.ratio_low = 1
        self.ratio_high = 3
        rmWanemDelay(self.wanemsessions[0])
        self.configureDelayJitterLossOnWanem()
        time.sleep(3)
        self.getBondedTunnelConfiguration()
        self.verifyDelayJitterLossIntroduced()
        self.verifyFEC()

        #assert_true(self.k_overhead > self.old_overhead)
        #self.old_overhead = self.k_overhead

        # Increase the loss to 5%
        self.delay_jitter_loss = "0 0 5"
        self.ratio_low = 1
        self.ratio_high = 3
        rmWanemDelay(self.wanemsessions[0])
        self.configureDelayJitterLossOnWanem()
        time.sleep(3)
        self.getBondedTunnelConfiguration()
        self.verifyDelayJitterLossIntroduced()
        self.verifyFEC()
        #assert_true(self.k_overhead > self.old_overhead)
