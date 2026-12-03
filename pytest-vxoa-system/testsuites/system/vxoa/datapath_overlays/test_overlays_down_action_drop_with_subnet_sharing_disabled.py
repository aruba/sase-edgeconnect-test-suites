import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.TestOverlaysDownActionDropWithSubnetSharingDisabled
]
class TestOverlaysDownActionDropWithSubnetSharingDisabled(SystemVxoaOverlaysDownAction, TestCase):
    """
    vxoa-3606:Verify flow uses Drop as its Overlay Down action when subnet sharing is disabled.
    author: yizhang
    """
    def init(self):
        self.exp_down_action = "drop"
        self.test = 2
        
    def test_OverlaysDownActionDropWithSubnetSharingDisabled(self):
        self.systemVxoaOverlaysDownAction()
