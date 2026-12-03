import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_reports_add_delete
]
class TestReportAddDelete(unittest.TestCase):
    """
    Verify add and delete report
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.rct = ReportConfTab()
        menu = Menu()
        menu.open(self.rct.menu_nav[0], self.rct.menu_nav[1])
        self.newreport = genRandomChar('alphabet', 8)
        self.rct.waitWaitingDialogInvisiable()
            
    def test_reportAddDelete(self):
        self.step.genStep("Create a new report: %s" % self.newreport)
        self.rct.createReport(self.newreport)
        
        self.step.genStep("Verify the report is created and selected currently")
        curr_report = self.rct.currentReport()
        self.step.genInfo("Current report: %s, Expected report: %s" % (curr_report, self.newreport))
        assert_equal(curr_report, self.newreport)
        assert_equal(self.rct.be.icon(attr=self.rct.el['icon report_label']).text, self.newreport)
        
        self.step.genStep("Delete the report")
        self.rct.deleteReports(self.newreport)
        
        self.step.genStep("Verify the report is removed from the list")
        report_list = self.rct.be.select(ui_name=self.rct.el['select def_reports']).options
        assert_true(self.newreport not in report_list)
       
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
