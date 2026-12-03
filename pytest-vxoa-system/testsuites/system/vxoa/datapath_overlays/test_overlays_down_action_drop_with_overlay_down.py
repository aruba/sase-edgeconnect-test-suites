import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.TestOverlaysDownActionDropWithOverlayDown
]
class TestOverlaysDownActionDropWithOverlayDown(SystemVxoaOverlaysDownAction, TestCase):
    """
    vxoa-3184:Verify flow uses Drop as its Overlay Down action when overlay is down.
    author: yizhang
    """
    def init(self):
        self.exp_down_action = "drop"
        self.test = 1
    
    def test_OverlaysDownActionDropWithOverlayDown(self):
        self.systemVxoaOverlaysDownAction()
