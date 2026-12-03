import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.TestOverlaysBrownoutLossWithBondingPolicyHighAvailability
]
class TestOverlaysBrownoutLossWithBondingPolicyHighAvailability(SystemVxoaOverlaysBrownoutLossWithDifferentBondingPolicy, TestCase):
    """
    vxoa-3468:Verify flow switches to the correct tunnel when exceeding loss threshold in Brownout mode -- High Availability.
    author: yizhang
    """
    def init(self):
        self.bonding_policy = 1 # High Availability
        self.loss_thres = 40
    
    def test_OverlaysBrownoutLossWithBondingPolicyHighAvailability(self):
        self.systemVxoaOverlaysBrownoutLossWithDifferentBondingPolicy()
