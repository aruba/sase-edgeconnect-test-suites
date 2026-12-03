import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.test_shaper_search
]
class TestShaperSearch(VxoaTableSearchTemp,unittest.TestCase):
    """
    sel-30 & sel-858: Verify the search function works well in the Shaper configuration page
    author: rwei
    """
    def init(self):
        self.page = Shaper()
        self.search_columns = [self.page.el['table hdr_tn']]
    
    def test_ShaperSearch(self):
        self.vxoaTableSearchTemp()
        self.step.genStep('Switch to inbound and verify the search function.')
        btn_inbd = self.page.be.button(ui_name=self.page.el['button def_inbound']).click(0.5)
        self.page.be.button(ui_name=self.page.el['button def_add_shaper']).click(0.5)
        self.vxoaTableSearchTemp()
