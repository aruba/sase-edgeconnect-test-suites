import pytest
from api.common.gms_dependency import *
from datetime import datetime, timedelta

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_report_scheduled_jobs_generated
]
class TestReportScheduledJobsGenerated(unittest.TestCase):
    """
    Verify scheduled job is generated once report is created
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.rct = ReportConfTab()
        self.tree = DynaTree()
        self.menu = Menu()
        self.menu.open(self.rct.menu_nav[0], self.rct.menu_nav[1])
        self.rct.waitWaitingDialogInvisiable()
        
    def test_ReportScheduledJobsGenerated(self):
        self.step.genStep('Create a report.')
        name = genRandomChar('alphabet', 8)
        self.rct.createReport(name)
        
        self.step.genStep('Verify new report "%s" is in the list.' % name)
        assert_true(name in self.rct.be.select(ui_name=self.rct.el['select def_reports']).options)
        exp_report = ['Orchestrator Report', self.tree.el['link tree_root'], name, self.rct.be.textarea(ui_name=self.rct.el['textarea def_schedule_report']).value]
        self.step.genInfo(exp_report)
        
        self.step.genStep('Open "Scheduled Jobs" tab and click on Refresh button.')
        self.sjt = ScheduledJobsTab()
        self.menu.open(self.sjt.menu_nav[0], self.sjt.menu_nav[1])
        self.sjt.be.button(ui_name=self.sjt.el['button def_refresh']).click()
        self.sjt.waitProgressBarInvisiable()
        
        self.step.genStep('Verify the new report scheduled job is generated.')
        ui = self.sjt.tb.data(columns=[self.sjt.el['table job'], self.sjt.el['table appliances'], self.sjt.el['table description'], self.sjt.el['table schedule']])
        assert_true(exp_report in ui)
        
    def tearDown(self):
        try:
            TabNav().switch(self.rct.menu_nav[1])
            self.rct.deleteReports()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
