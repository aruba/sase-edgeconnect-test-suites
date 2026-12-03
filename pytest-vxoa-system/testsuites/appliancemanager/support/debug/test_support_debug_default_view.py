import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.debugfiles,
    pytest.mark.test_support_debug_default_view
]
class TestDebugFilesDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    sel-627: Verify the default view of Debug Files page
    author: rwei
    """
    def init(self):
        self.page = SupportDebug()
        self.exp_btn_status = {self.page.el['button def_download']:False, self.page.el['button def_view_all']:True,
                               self.page.el['button def_view_logs']:True,self.page.el['button def_view_sysdump']:True,
                               self.page.el['button def_view_snapshot']:True,self.page.el['button def_view_tcpdump']:True,
                               self.page.el['button def_gen_sysdump']:True,self.page.el['button def_refresh']:True}
        self.title_section = self.page.be.icon(attr=self.page.el['icon container']).xpath
    
    def after(self):
        self.step.genStep("Verify the active view is 'All'")
        button_attr = self.page.be.button(ui_name=self.page.el['button def_view_all']).attr_class
        assert_true(self.page.be.el['common_element']['icon active_status'] in button_attr)
        
    def test_DebugFilesDefaultView(self):
        self.vxoaDefaultViewTemp()
