import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.test_shaper_add_edit_del_with_dual_router_bonding,
    pytest.mark.skip()
]
class TestShaperAddEditDelWithDualRouterBonding(VxoaAddEditDelShaperWithDiffModeTemp,unittest.TestCase):
    """
    sel-465 & sel-864: verify the all shapers can be added/edited/deleted in Dual Router mode with bonding enabling for both inbound and outbound.
    author:wchen
    """
    def init(self):
        self.mode = "dual_router_bonding"
        
    def test_shaperAddEditDelWithDualRouterBonding(self):
        self.vxoaAddEditDelShaperWithDiffModeTemp()
