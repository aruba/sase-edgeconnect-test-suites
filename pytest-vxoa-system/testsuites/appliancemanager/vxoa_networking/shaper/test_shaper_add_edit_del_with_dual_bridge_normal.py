import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.test_shaper_add_edit_del_with_dual_bridge_normal,
    pytest.mark.skip()
]
###Disable this case for appliance bug: After this case, appliance can not be connected.

class TestShaperAddEditDelWithDualBridgeNormal(VxoaAddEditDelShaperWithDiffModeTemp,unittest.TestCase):
    """
    sel-167 & sel-862: verify the all shapers can be added/edited/deleted in Dual Bridge mode with bonding disabling for both inbound and outbound.
    author:bdong
    """
    def init(self):
        self.mode = "dual_bridge_normal"
        
    def test_shaperAddEditDelWithDualBridgeNormal(self):
        self.vxoaAddEditDelShaperWithDiffModeTemp()
