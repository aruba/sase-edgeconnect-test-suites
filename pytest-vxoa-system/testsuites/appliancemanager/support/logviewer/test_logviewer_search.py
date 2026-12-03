import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.logviewer,
    pytest.mark.test_logviewer_search
]
class TestLogViewerSearch(VxoaTableSearchTemp,unittest.TestCase):
    """
    Verify the Search Function works well -- Administration - Log Viewer
    author: rwei
    """
    def init(self):
        self.page = SupportLogViewer()
        self.search_columns = [self.page.el['table audit_datetime']]
    
    def test_LogViewerSearch(self):
        opts = [[self.page.el['text option_event'],self.page.el['table event_datetime']],
                [self.page.el['text option_audit'],self.page.el['table audit_datetime']],
                [self.page.el['text option_alarm'],self.page.el['table alarm_datetime']]]
        for opt in opts:
            self.step.genStep("Switch to %s table" % opt[0])
            self.page.be.select(ui_name=self.page.el['select def_type']).set(opt[0])
            self.page.be.inputbox(ui_name=self.page.el['inputbox def_records'], axes='following-sibling', ignore_hidden=True).set(10)
            self.page.be.button(ui_name=self.page.el['button def_retrieve_logs']).click(1)
            self.page.waitWaitingDialogInvisiable(timeout=60)
            self.search_columns = [opt[1]]
            self.vxoaTableSearchTemp()
