import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.awavx,
    pytest.mark.awart,
    pytest.mark.test_config_wizard_default_view
]
class TestConfigWizardDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    VXOA-50729:Verify default view of "Configuration Wizard" is right for VX.
    author: bdong
    """
    def init(self):
        self.page = InitConfWizard()
        self.exp_btn_status = {self.page.el['button def_save']:False, self.page.el['button def_cancel']:True,
                               self.page.el['button def_close']:True}
        self.title_section = self.page.be.icon(attr=self.page.el['icon sec_wizard_dlg']).xpath
        self.el_section = self.page.be.icon(attr=self.page.el['icon sec_wizard_dlg']).xpath
        self.help_link = False
    
    def el_is_displayed(self):
        for key,val in self.page.be.dict_filter(self.page.el,['inputbox def_','checkbox def_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            tgt_el = self.page.be.auto_detect(element_type=key, ui_name=val, section=self.el_section)
            assert_true(tgt_el.is_displayed())
            assert_true(tgt_el.is_enabled())

    def verify_title(self):
        self.step.genStep("Verify the title is '%s'." % self.page.el['text title'])
        assert_true(self.page.be.text(ui_name=self.page.el['text title'], section=self.title_section).is_displayed())

    def test_config_wizard_default_view(self):
        self.vxoaDefaultViewTemp()
