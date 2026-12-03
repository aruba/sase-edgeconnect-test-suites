import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.TestOverlaysBrownoutLossWithBondingPolicyHighThroughput
]
class TestOverlaysBrownoutLossWithBondingPolicyHighThroughput(SystemVxoaOverlaysBrownoutLossWithDifferentBondingPolicy, TestCase):
    """
    vxoa-3466:Verify flow switches to the correct tunnel when exceeding loss threshold in Brownout mode -- High Throughput.
    author: yizhang
    """
    def init(self):
        self.bonding_policy = 3 # High Throughput
        self.loss_thres = 10
    
    def test_OverlaysBrownoutLossWithBondingPolicyHighThroughput(self):
        self.systemVxoaOverlaysBrownoutLossWithDifferentBondingPolicy()
