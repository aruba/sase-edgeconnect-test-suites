import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.TestOverlaysBrownoutLossWithBondingPolicyHighQuality
]
class TestOverlaysBrownoutLossWithBondingPolicyHighQuality(SystemVxoaOverlaysBrownoutLossWithDifferentBondingPolicy, TestCase):
    """
    vxoa-3185:Verify flow switches to the correct tunnel when exceeding loss threshold in Brownout mode -- High Quality.
    author: yizhang
    """
    def init(self):
        self.bonding_policy = 2 # High Quality
        self.loss_thres = 10
    
    def test_OverlaysBrownoutLossWithBondingPolicyHighQuality(self):
        self.systemVxoaOverlaysBrownoutLossWithDifferentBondingPolicy()
