import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.licensetab,
    pytest.mark.test_licensetab_default_view,
    pytest.mark.sanity_test
]
class TestLicensetabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify License tab default view
    author: rwei
    """
    def init(self):
        self.report = Licensestab()
        self.exp_btn_status = {self.report.el['button def_refresh']:True}
        self.help_link = True
        
    def before(self):
        self.step.genStep("verify the text is displayed ")
        assert_true(self.report.be.text(ui_name=self.report.el['text oches'],section=self.report.be.icon(attr=self.report.el['icon lic_sum']).xpath).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text app'],section=self.report.be.icon(attr=self.report.el['icon lic_sum']).xpath).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text nx'],section=self.report.be.icon(attr=self.report.el['icon lic_sum']).xpath).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text vx'],section=self.report.be.icon(attr=self.report.el['icon lic_sum']).xpath).is_displayed())
        
    def verifyTable(self):
        self.step.genStep("Verify table header is correct.")
        exp_hdr = [self.report.el['table edit'],self.report.el['table hostname'],self.report.el['table model'],self.report.el['table serial_no'],self.report.el['table lic_start'],self.report.el['table lic_end'],self.report.el['table saas']]
        act_hdr = [x for x in self.report.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
        
    def test_licensetabDefaultView(self):
        self.reportDefaultViewTemp()
        
