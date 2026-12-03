import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_fec,
    pytest.mark.datapath_fec_common,
    pytest.mark.test_fec_create_bonded_tunnel_with_one_link_and_ht_as_bonding_policy_no_loss
]
class TestCreateBondedTunnelWithOneLinkAndHTAsBondingPolicyNoLoss(SystemVxoaFECTemp,TestCase):
    """
    VXOA-45981:CABT with one link and HT as BP. Verify tunnel with "show int tunnel <BT> configured"
    With no loss the Fec ratio (cur) should be 0 and Fec on (cur) should be no
    author: Roxanne
    """

    def init(self):
        self.bonding_policy = 3
        self.overlay_name = "one_link"
        self.ratio_low = 2000
        self.ratio_high = 6000
        self.beyond81911 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0366')))
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')
        if self.beyond831:
            self.tunnel_config = ['auto', 'no', '1:5']
        else:
            self.tunnel_config = ['enable', 'no', '1:5']

    def configureDelayJitterLossOnWanem(self):
        pass

    def test_fec_create_bonded_tunnel_with_one_link_and_ht_as_bonding_policy_no_loss(self):
        self.systemVxoaFECTemp()