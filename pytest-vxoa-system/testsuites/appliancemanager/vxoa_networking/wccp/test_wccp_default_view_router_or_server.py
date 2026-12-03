import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.awart,
    pytest.mark.TestConfWCCPDefaultViewRouterOrServer
]
class TestConfWCCPDefaultViewRouterOrServer(VxoaDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "WCCP" page in router or server mode.
    author: yizhang
    """
    def init(self):
        self.page = WCCP()
        self.exp_btn_status = {self.page.el['button def_add_sg']: True,
                                self.page.el['button def_refresh']: True,
                                self.page.el['button def_apply']: False,
                                self.page.el['button def_cancel']: False}
        self.title_section = self.page.be.icon(attr=self.page.el['icon title_section'])
        self.help_section = self.title_section.xpath
        
    def el_is_displayed(self):
        self.step.genInfo("Verify summary is '%s'." % self.page.el['text orig_total'])
        assert_equal(self.page.be.icon(attr=self.page.el['icon summary']).text, self.page.el['text orig_total'])
    
    def after(self):
        self.step.genStep("Verify elements in dialog 'Service Group Advanced Settings' are displayed.")
        self.page.be.button(ui_name=self.page.el['button def_add_sg']).click()
        self.page.be.icon(attr=self.page.el['icon detail'], section=self.page.tb.select(column=self.page.el['table adv_settings'])['xpath']).click(2)
        el_section = self.page.be.icon(attr=self.page.el['icon details_dialog'], ignore_hidden=True).xpath
        for key,val in list(self.page.be.dict_filter(self.page.el, [' sgd_']).items()):
            self.step.genInfo('Verify "%s" is displayed.' % val)
            assert_true(self.page.be.auto_detect(element_type=key, ui_name=val, section=el_section).is_displayed())
        self.page.be.button(ui_name=self.page.el['button def_cancel'], section=el_section).click(2)
    
    def test_ConfWCCPDefaultViewRouterOrServer(self):
        self.vxoaDefaultViewTemp()
