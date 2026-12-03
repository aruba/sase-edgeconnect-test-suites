import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.test_shaper_add_edit_del_with_single_router_normal
]
class TestShaperAddEditDelWithSingleRouterNormal(VxoaAddEditDelShaperWithDiffModeTemp,unittest.TestCase):
    """
    sel-865 & sel-464: verify the all shapers can be added/edited/deleted in Single Router mode with bonding disabling for both inbound and outbound.
    author:bdong
    """
    def init(self):
        self.mode = "single_router_normal"
        
    def test_shaperAddEditDelWithSingleRouterNormal(self):
        self.vxoaAddEditDelShaperWithDiffModeTemp()
