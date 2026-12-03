import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.awart,
    pytest.mark.TestConfWCCPSearch
]
class TestConfWCCPSearch(VxoaTableSearchTemp,unittest.TestCase):
    """
    Verify the search function of WCCP page.
    author: yizhang
    """
    def init(self):
        self.page = WCCP()
        
    def before(self):
        for i in range(3):
            self.page.be.button(ui_name=self.page.el['button def_add_sg']).click(1)
    
    def test_ConfWCCPSearch(self):
        self.vxoaTableSearchTemp()
