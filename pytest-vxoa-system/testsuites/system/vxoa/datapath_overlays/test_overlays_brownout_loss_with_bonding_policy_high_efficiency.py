import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.TestOverlaysBrownoutLossWithBondingPolicyHighEfficiency
]
class TestOverlaysBrownoutLossWithBondingPolicyHighEfficiency(SystemVxoaOverlaysBrownoutLossWithDifferentBondingPolicy, TestCase):
    """
    vxoa-3467:Verify flow switches to the correct tunnel when exceeding loss threshold in Brownout mode -- High Efficiency.
    author: yizhang
    """
    def init(self):
        self.bonding_policy = 4 # High Efficiency
        self.loss_thres = 10
    
    def test_OverlaysBrownoutLossWithBondingPolicyHighEfficiency(self):
        self.systemVxoaOverlaysBrownoutLossWithDifferentBondingPolicy()
