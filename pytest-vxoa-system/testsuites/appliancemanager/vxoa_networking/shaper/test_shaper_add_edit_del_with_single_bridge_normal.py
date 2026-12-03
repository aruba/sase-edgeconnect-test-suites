import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.test_shaper_add_edit_del_with_single_bridge_normal
]
class TestShaperAddEditDelWithSingleBridgeNormal(VxoaAddEditDelShaperWithDiffModeTemp,unittest.TestCase):
    """
    sel-462 & sel-867: verify the all shapers can be added/edited/deleted in Single Bridge mode with bonding disabling for both inbound and outbound.
    author:wchen
    """
    def init(self):
        self.mode = "single_bridge_normal"
        
    def test_shaperAddEditDelWithSingleBridgeNormal(self):
        self.vxoaAddEditDelShaperWithDiffModeTemp()
