import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.auditlogs,
    pytest.mark.test_auditlogs_tab_default_view,
    pytest.mark.sanity_test
]

class TestAuditlogsTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of auditlogs tab
    author: zzhou
    """
    def init(self):
        self.report = AuditlogsTab()
        self.exp_btn_status = {self.report.el['button def_auto_refresh']:True,self.report.el['button def_all']:True,self.report.el['button def_complete']:True,
                               self.report.el['button def_progress']:True,self.report.el['button def_queued']:True,
                               self.report.el['button def_pause']:True}
        self.help_link = True
        
    def before(self):
        self.step.genInfo("check the all and refresh status")
        btn_act = self.report.be.button(ui_name=self.report.el['button def_all'])
        assert_true(self.report.be.el['common_element']['icon active_status'] in btn_act.loc.get_attribute('class'))
        
        btn_refresh = self.report.be.button(ui_name=self.report.el['button def_auto_refresh'])
        assert_true(self.report.be.el['common_element']['icon active_status'] in btn_refresh.loc.get_attribute('class'))
    
    def test_AuditlogsTabDefaultView(self):
        self.reportDefaultViewTemp()
