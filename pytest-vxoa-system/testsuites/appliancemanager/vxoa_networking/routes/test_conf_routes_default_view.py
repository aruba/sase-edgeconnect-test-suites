import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.routes,
    pytest.mark.test_conf_routes_default_view
] 
class TestRoutesDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of "routes" is correct
    author: llei 
    """
    def init(self):
        self.page = ConfRoutes()
        self.help_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        self.exp_btn_status = {self.page.el['button def_apply']:False, self.page.el['button def_cancel']:False}
    
    def el_is_displayed(self):
        self.step.genStep('Verify the button is displayed .')
        assert_true(self.page.be.button(ui_name=self.page.el['button mgmt_add_new_route']).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button mgmt_add_new_route']).is_enabled())
        
        self.step.genStep('Verify the inputbox search is displayed .')
        assert_true(self.page.be.inputbox(ui_name=self.page.el['inputbox def_search']).is_displayed())
        
    def test_routesDefaultView(self):
        self.vxoaDefaultViewTemp()
