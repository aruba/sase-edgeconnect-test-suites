import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.test_shaper_add_edit_del_with_single_router_bonding,
    pytest.mark.skip()
]
class TestShaperAddEditDelWithSingleRouterBonding(VxoaAddEditDelShaperWithDiffModeTemp,unittest.TestCase):
    """
    sel-463 & sel-866: verify the all shapers can be added/edited/deleted in Single Router mode with bonding enabling for both inbound and outbound.
    author:wchen
    """
    def init(self):
        self.mode = "single_router_bonding"
        
    def test_shaperAddEditDelWithSingleRouterBonding(self):
        self.vxoaAddEditDelShaperWithDiffModeTemp()
