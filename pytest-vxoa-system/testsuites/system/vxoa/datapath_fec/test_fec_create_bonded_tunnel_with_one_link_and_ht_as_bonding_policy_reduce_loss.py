import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_fec,
    pytest.mark.datapath_fec_common,
    pytest.mark.test_fec_create_bonded_tunnel_with_one_link_and_ht_as_bonding_policy_reduce_loss
]
class TestCreateBondedTunnelWithOneLinkAndHTAsBondingPolicyReduceLoss(SystemVxoaFECTemp,TestCase):
    """
    VXOA-45983:CABT with one link and HT as BP. Verify tunnel with "show int tunnel <BT> configured"
    Reduce the loss to 0% and check the curr FEC ratio (cur) in the CLI 1:5 and Fec on (cur) should be no. Also verify live view and see the decrease in bandwidth
    author: Roxanne
    """

    def init(self):
        self.bonding_policy = 3
        self.overlay_name = "one_link"
        self.delay_jitter_loss = "0 0 0.5"
        self.ratio_low = 4
        self.ratio_high = 20
        self.beyond81911 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0366')))
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')
        if self.beyond831:
            self.tunnel_config = ['auto','yes', '1:5']
        else:
            self.tunnel_config = ['enable', 'yes', '1:5']

    def test_fec_create_bonded_tunnel_with_one_link_and_ht_as_bonding_policy_reduce_loss(self):
        self.systemVxoaFECTemp()

        self.step.genStep('Remove the loss on wanem1')
        self.tunnel_config = ['auto', 'no', '1:5']
        self.ratio_low = 10
        self.ratio_high = 10000
        rmWanemDelay(self.wanemsessions[0])
        self.step.genStep('Wait for 100 secs.')
        time.sleep(100)
        self.getBondedTunnelConfiguration()
        self.verifyFEC()

