import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.test_shaper_add_edit_del_with_server
]
class TestShaperAddEditDelWithServer(VxoaAddEditDelShaperWithDiffModeTemp,unittest.TestCase):
    """
    sel-468 & sel-861: verify the all shapers can be added/edited/deleted in Server mode for both inbound and outbound.
    author:bdong
    """
    def init(self):
        self.mode = "single_server_normal"
        
    def test_shaperAddEditDelWithServer(self):
        self.vxoaAddEditDelShaperWithDiffModeTemp()
