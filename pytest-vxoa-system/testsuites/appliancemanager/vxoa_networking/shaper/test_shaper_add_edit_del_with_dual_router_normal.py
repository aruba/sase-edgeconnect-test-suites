import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.test_shaper_add_edit_del_with_dual_router_normal
]
class TestShaperAddEditDelWithDualRouterNormal(VxoaAddEditDelShaperWithDiffModeTemp,unittest.TestCase):
    """
    sel-466 & sel-863: verify the all shapers can be added/edited/deleted in Dual Router mode with bonding disabling for both inbound and outbound.
    author:bdong
    """
    def init(self):
        self.mode = "dual_router_normal"
        
    def test_shaperAddEditDelWithDualRouterNormal(self):
        self.vxoaAddEditDelShaperWithDiffModeTemp()
