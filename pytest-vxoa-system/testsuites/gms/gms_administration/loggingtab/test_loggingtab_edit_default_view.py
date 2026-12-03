import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.loggingtab,
    pytest.mark.test_loggingtab_edit_default_view
]
class TestLoggingTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "Logging"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = LoggingTab()
        self.report.vel = self.report.be.el['vxoa_support_log_set']
        self.exp_btn_status = {self.report.vel['button def_add']:True}
    
    def after(self):
        self.step.genStep("Verify section titles are displayed.")
        assert_true(self.report.be.text(ui_name=self.report.vel['text log_fac_title'], section=self.report.be.icon(attr=self.report.vel['section log_section_fac'], ignore_hidden=True).xpath).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.vel['text log_receiver_title'], section=self.report.be.icon(attr=self.report.vel['section log_section_receiver'], ignore_hidden=True).xpath).is_displayed())
        
    def test_LoggingTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
