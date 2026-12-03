import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.TestOverlaysDownActionPassThroughWithSubnetSharingDisabled
]
class TestOverlaysDownActionPassThroughWithSubnetSharingDisabled(SystemVxoaOverlaysDownAction, TestCase):
    """
    vxoa-3604:Verify flow uses Pass Through as its Overlay Down action when subnet sharing is disabled.
    author: yizhang
    """
    def init(self):
        self.exp_down_action = "pass-through"
        self.test = 2
        
    def test_OverlaysDownActionPassThroughWithSubnetSharingDisabled(self):
        self.systemVxoaOverlaysDownAction()
