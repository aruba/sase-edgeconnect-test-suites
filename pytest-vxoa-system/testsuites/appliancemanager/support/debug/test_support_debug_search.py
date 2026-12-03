import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.debugfiles,
    pytest.mark.test_support_debug_search
]
class TestDebugFilesSearch(VxoaTableSearchTemp,unittest.TestCase):
    """
    sel-633: Verify 'Search' works correctly -- Debug Files page
    author: rwei
    """
    def init(self):
        self.page = SupportDebug()
        
    def before(self):
        self.page.be.select(ui_name=self.page.el['select show']).set(self.page.el['text option_all'])
    
    def test_DebugFilesSearch(self):
        self.vxoaTableSearchTemp()
