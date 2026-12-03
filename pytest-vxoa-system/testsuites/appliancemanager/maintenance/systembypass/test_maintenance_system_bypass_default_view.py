import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.systembypass,
    pytest.mark.test_maint_system_bypass_default_view
] 
class Testsystembypassdefaultview(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of System Bypass is correct
    author: llei
    """
    def init(self):
        self.page = Systembypass()
        self.step.genStep("Get supportsBypass from Rest")
        rest_data = self.page.parseSystemRest()
        self.rest_support = rest_data['supportsBypass']
        self.help_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
       
    def test_systembypassdefaultview(self):
        self.vxoaDefaultViewTemp()
        
    def el_is_displayed(self):
        self.step.genStep("Verify page title 'Bypass' and help icon '?'  are displayed.")
        assert_true(self.page.el['text sub_title'] in self.page.be.icon(attr=self.page.el['icon title_section']).text)
        assert_true(self.page.el['text sub_help']in self.page.be.icon(attr=self.page.el['icon title_section']).text)
        
        if self.rest_support:
            self.step.genStep("verify the text 'Configured State' and 'Current State' are displayed")
            assert_true(self.page.be.text(ui_name=self.page.el['text con_state']).is_displayed())
            assert_true(self.page.be.text(ui_name=self.page.el['text cur_state']).is_displayed())
            
            self.step.genStep("verify the button 'Bypass' is displayed")
            assert_true(self.page.be.button(ui_name=self.page.el['button bypass']).is_displayed())
        else:
            self.step.genStep("verify the text 'System does not support bypass mode' is displayed")
            assert_true(self.page.be.text(ui_name=self.page.el['text notsupport_msg']).is_displayed())
        

