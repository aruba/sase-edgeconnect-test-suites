import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_https_certificate,
    pytest.mark.test_template_groups_https_certificate_default_view,
    pytest.mark.sanity_test
]
class TestTemplateGroupsHttpscertificateDefaultView(ReportDefaultViewTemp, unittest.TestCase):
    """
    GMS-10325: Verify default view of template HTTPS Certficate
    author: zzhou
    """
    def init(self):
        self.report = TemplateGroups()
        self.report.el = self.report.be.el['gms_templates_https_certificate']
        self.exp_btn_status = {self.report.el['button def_upload']:False}
        self.help_link = True
    
    def before(self):
        temp = self.report.be.el['gms_templates']['link tn_https_certificate']
        self.step.genStep("Switch to '%s'." % temp)
        self.report.switchTemplate(temp)
        self.help_section = self.report.be.icon(attr=self.report.el['icon help_section']).xpath
        self.el_section = self.report.be.icon(attr=self.report.el['icon page_content']).xpath
        
    def after(self):
        self.step.genStep("Select radiobutton %s and verify button %s is enabled." % (self.report.el['radiobutton def_custom'], self.report.el['button def_upload']))
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_custom']).set(True)
        assert_true(self.report.be.button(ui_name=self.report.el['button def_upload']).is_enabled())
        self.step.genStep("Click on button %s." % self.report.el['button def_upload'])
        self.report.be.button(ui_name=self.report.el['button def_upload']).click()
        self.step.genStep("Verify elements in dialog %s are displayed." % self.report.el['text add_dlg_title'])
        add_dlg = self.report.be.icon(attr=self.report.el['icon add_section'])
        assert_true(add_dlg.is_displayed())
        sec = add_dlg.loc.find_element_by_xpath("..")
        for key,val in self.report.be.dict_filter(self.report.el,['add_dlg_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            element = self.report.be.auto_detect(element_type=key, ui_name=val, section=sec)
            assert_true(element.is_displayed())
            if val == self.report.el['button add_dlg_add']:
                assert_false(element.is_enabled())
            elif val == self.report.el['button add_dlg_cancel']:
                assert_true(element.is_enabled())
        self.step.genStep("Click on Cancel button to close the dialog and verify dialog is closed.")
        self.report.be.button(ui_name=self.report.el['button add_dlg_cancel'],section=sec).click()
        assert_false(add_dlg.is_displayed())
        self.step.genStep("Reopen the dialog and verify dialog is displayed.")
        self.report.be.button(ui_name=self.report.el['button def_upload']).click()
        assert_true(add_dlg.is_displayed())
        add_dlg = self.report.be.icon(attr=self.report.el['icon add_section'])
        sec = add_dlg.loc.find_element_by_xpath("..")
        self.step.genStep("Click on X to close the dialog and verify dialog is closed.")
        self.report.be.icon(attr=self.report.be.el['common_element']['icon dlg_titlebar_close'],section=sec).click()
        assert_false(add_dlg.is_displayed())
        
    def test_TemplateGroupsHttpscertificateDefaultView(self):
        self.reportDefaultViewTemp()
