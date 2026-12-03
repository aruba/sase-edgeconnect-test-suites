import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.https_certificate,
    pytest.mark.test_https_certificate_default_view,
    pytest.mark.sanity_test
]
class TestHttpscertificateDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of https certificate 
    author: zzhou
    """
    def init(self):
        self.report = Httpscertificate()
        self.exp_btn_status = {self.report.el['button def_upload']:True,self.report.el['button def_cancel']:True}
        
    def before(self):
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole']).xpath
        self.help_link = False
        
        self.step.genStep("Verify dialog '%s' is displayed." % self.report.el['text def_dialog_title'])
        assert_true(self.report.be.icon(attr=self.report.el['icon whole']).is_displayed())
        
        self.step.genStep('Verify close icon is displayed and enabled.')
        assert_true(self.report.be.icon(attr=self.report.el['icon close'],section=self.el_section).is_displayed())
        assert_true(self.report.be.icon(attr=self.report.el['icon close'],section=self.el_section).is_enabled())
        
        self.step.genStep("Click on 'X' to close the dialog.")
        self.report.be.icon(attr=self.report.el['icon close'],section=self.el_section).click(1)
        
        self.step.genStep("Verify dialog is closed.")
        assert_false(self.report.be.icon(attr=self.report.el['icon whole']).is_displayed())
        
        self.step.genStep("Reopen the dialog.")
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
    def after(self):
        self.step.genStep("Click on button Cancel.")
        self.report.be.button(ui_name=self.report.el['button def_cancel'], section=self.el_section).click(1)
        
        self.step.genStep("Verify dialog is closed.")
        assert_false(self.report.be.icon(attr=self.report.el['icon whole']).is_displayed())

    def test_httpscertificateDefaultView(self):
        self.reportDefaultViewTemp()
        

        
