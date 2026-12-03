import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_default_view
]
class TestConfigRoutesTabDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of "Config- Routes tab" is correct
    author: zzhou
    """
    def init(self):
        self.page = ConfRoutesTab()
        self.exp_btn_status = {self.page.el['button def_apply']:False, self.page.el['button def_cancel']:False}
        self.help_section=self.link_section = self.page.be.icon(attr=self.page.el['icon main_content_title']).xpath
        self.target_url = {self.page.el['link widget_peer']:self.drive_data['urls'][0], self.page.el['link widget_admin']:self.drive_data['urls'][1], self.page.el['link widget_bgp']:self.drive_data['urls'][2]}

    def el_is_displayed(self):
        refresh_btn = self.page.be.button(ui_name=self.page.el['button refresh'])
        assert_true(refresh_btn.is_displayed and refresh_btn.is_enabled())
        assert_true(self.page.be.inputbox(ui_name=self.page.el['inputbox def_search']).is_displayed())
     
    def test_ConfigRoutestabDefaultView(self):
        self.vxoaDefaultViewTemp()
        
            
        

