import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.change_log_level,
    pytest.mark.test_clg_default_view,
    pytest.mark.sanity_test
]
class TestClgDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    GMS-10622:Verify default veiw of page "Change Log Level" is right.
    author: bdong
    """
    def init(self):
        self.report = ChangeLogLevel()
        self.exp_btn_status = {self.report.el['button def_save']:False,self.report.el['button def_close']:True}
        
    def before(self):
        self.el_section = self.report.be.icon(attr=self.report.be.el['common_element']['icon whole_dlg']).xpath
        
    def after(self):
        self.report.be.button(ui_name=self.report.el['button def_close_x'], section=self.el_section).click()
        
    def test_ClgDefaultView(self):
        self.reportDefaultViewTemp()
        
