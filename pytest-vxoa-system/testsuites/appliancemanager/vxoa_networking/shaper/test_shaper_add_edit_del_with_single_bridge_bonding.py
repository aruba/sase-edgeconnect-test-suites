import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.test_shaper_add_edit_del_with_single_bridge_bonding,
    pytest.mark.skip()
]
class TestShaperAddEditDelWithSingleBridgeBonding(VxoaAddEditDelShaperWithDiffModeTemp,unittest.TestCase):
    """
    sel-461 & sel-868: verify the all shapers can be added/edited/deleted in Single Bridge mode with bonding enabling for both inbound and outbound.
    author:wchen
    """
    def init(self):
        self.mode = "single_bridge_bonding"
        
    def test_shaperAddEditDelWithSingleBridgeBonding(self):
        self.vxoaAddEditDelShaperWithDiffModeTemp()
