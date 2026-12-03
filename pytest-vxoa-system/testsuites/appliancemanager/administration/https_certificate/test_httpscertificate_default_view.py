import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.httpscertificate,
    pytest.mark.test_httpscertificate_default_view
]
class TestHTTPSCertificateDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    sel-1387:Verify the default view of "HTTPS Certificate" page
    author: yizhang
    """
    def init(self):
        self.page = AdminHTTPSCertificate()
        self.exp_btn_status = {self.page.el['button def_upload']:False}
        self.help_section = self.page.be.icon(attr=self.page.el['icon help_section']).xpath
    
    def before(self):
        self.step.genStep("Verify button Refresh is displayed and enabled.")
        btn_refresh = self.page.be.button(ui_name=self.page.el['button refresh'])
        assert_true(btn_refresh.is_displayed and btn_refresh.is_enabled())
        self.step.genStep("Verify buttons Apply and Cancel are displayed and disabled.")
        sec = self.page.be.button(ui_name=self.page.el['button apply']).loc.find_element_by_xpath("..")
        btn_apply = self.page.be.button(ui_name=self.page.el['button apply'], section=sec)
        btn_cancel = self.page.be.button(ui_name=self.page.el['button cancel'], section=sec)
        assert_true(btn_apply.is_displayed() and not btn_apply.is_enabled() and btn_cancel.is_displayed() and not btn_cancel.is_enabled())
    
    def after(self):
        self.step.genStep("Select radiobutton %s and verify button %s is enabled." % (self.page.el['radiobutton def_custom'], self.page.el['button def_upload']))
        self.page.be.radiobutton(ui_name=self.page.el['radiobutton def_custom']).set(True)
        assert_true(self.page.be.button(ui_name=self.page.el['button def_upload']).is_enabled())
        self.step.genStep("Click on button %s." % self.page.el['button def_upload'])
        self.page.be.button(ui_name=self.page.el['button def_upload']).click()
        self.step.genStep("Verify elements in dialog %s are displayed." % self.page.el['text add_dlg_title'])
        add_dlg = self.page.be.icon(attr=self.page.el['icon add_section'])
        assert_true(add_dlg.is_displayed())
        sec = add_dlg.loc.find_element_by_xpath("..")
        for key,val in self.page.be.dict_filter(self.page.el,['add_dlg_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            element = self.page.be.auto_detect(element_type=key, ui_name=val, section=sec)
            assert_true(element.is_displayed())
            if val == self.page.el['button add_dlg_add']:
                assert_false(element.is_enabled())
            elif val == self.page.el['button add_dlg_cancel']:
                assert_true(element.is_enabled())
        self.step.genStep("Click on Cancel button to close the dialog and verify dialog is closed.")
        self.page.be.button(ui_name=self.page.el['button add_dlg_cancel'],section=sec).click()
        assert_false(add_dlg.is_displayed())
        self.step.genStep("Reopen the dialog and verify dialog is displayed.")
        self.page.be.button(ui_name=self.page.el['button def_upload']).click()
        assert_true(add_dlg.is_displayed())
        self.step.genStep("Click on X to close the dialog and verify dialog is closed.")
        self.page.be.icon(attr=self.page.be.el['common_element']['icon dlg_titlebar_close'],section=sec).click()
        assert_false(add_dlg.is_displayed())
        
    def test_HTTPSCertificateDefaultView(self):
        self.vxoaDefaultViewTemp()
