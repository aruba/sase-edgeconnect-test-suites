import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_report_scheduled_jobs_removed
]
class TestReportScheduledJobsRemoved(unittest.TestCase):
    """
    Verify scheduled job or report will be removed when another one is deleted
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.rct = ReportConfTab()
        self.tabnav = TabNav()
        self.menu = Menu()
        self.menu.open(self.rct.menu_nav[0], self.rct.menu_nav[1])
        self.rct.waitWaitingDialogInvisiable()
    
    def test_ReportScheduledJobsRemoved(self):
        self.step.genStep('Create a report.')
        name = genRandomChar('alphabet', 8)
        self.rct.createReport(name)
        
        self.step.genStep('Verify the corresponding scheduled job is generated in "Scheduled Jobs" tab.')
        sjt = self.sjt = ScheduledJobsTab()
        self.menu.open(sjt.menu_nav[0], sjt.menu_nav[1])
        sjt.be.button(ui_name=sjt.el['button def_refresh']).click()
        sjt.waitProgressBarInvisiable()
        ui = sjt.tb.data(sjt.el['table description'], True)
        assert_true([name] in ui)
        
        self.step.genStep('Click X to delete the scheduled job.')
        sjt.tb.delete(name)
        
        self.step.genStep('Verify "Delete Scheduled Job" dialog is poped up. Text "Delete Scheduled Job: ?" is displayed.')
        assert_true(sjt.be.text(ui_name=sjt.el['text msg_delete_confirm'] % name).is_displayed())
        
        self.step.genStep('Click on Cancel button.')
        sjt.be.button(ui_name=sjt.el['button cancel']).click(1)
        
        self.step.genStep('Verify the scheduled job is not deleted.')
        assert_true(assertRecordsEqual(ui, sjt.tb.data(sjt.el['table description'], True)))
        self.tabnav.switch(self.rct.menu_nav[1])
        assert_true(name in self.rct.be.select(ui_name=self.rct.el['select def_reports']).options)
        
        self.step.genStep('Click X again and then click on Delete button.')
        self.tabnav.switch(sjt.menu_nav[1])
        sjt.tb.delete(name)
        sjt.be.button(ui_name=sjt.el['button delete']).click()
        
        self.step.genStep('Verify "%s" is displayed.' % sjt.el['text msg_delete_success'])
        assert_true(sjt.be.text(ui_name=sjt.el['text msg_delete_success']).is_displayed())
        
        self.step.genStep('Verify the scheduled job is deleted.')
        assert_true([name] not in sjt.tb.data(sjt.el['table description'], True))
        
        self.step.genStep('Verify the report is also deleted.')
        self.tabnav.switch(self.rct.menu_nav[1])
        assert_true(name not in self.rct.be.select(ui_name=self.rct.el['select def_reports']).options)
        
        self.step.genStep('Create a report.')
        name = genRandomChar('alphabet', 8)
        self.rct.createReport(name)
        
        self.step.genStep('Verify the corresponding scheduled job is generated.')
        self.tabnav.switch(sjt.menu_nav[1])
        sjt.be.button(ui_name=sjt.el['button def_refresh']).click()
        sjt.waitProgressBarInvisiable()
        ui = sjt.tb.data(sjt.el['table description'], True)
        assert_true([name] in ui)
        
        self.step.genStep('Delete the report.')
        self.tabnav.switch(self.rct.menu_nav[1])
        self.rct.waitWaitingDialogInvisiable()
        self.rct.deleteReports(name)
        assert_true(name not in self.rct.be.select(ui_name=self.rct.el['select def_reports']).options)
        
        self.step.genStep('Verify the corresponding scheduled job is also deleted.')
        self.tabnav.switch(sjt.menu_nav[1])
        sjt.be.button(ui_name=sjt.el['button def_refresh']).click()
        sjt.waitProgressBarInvisiable()
        ui = sjt.tb.data(sjt.el['table description'], True)
        assert_true([name] not in ui)
        
    def tearDown(self):
        try:
            self.tabnav.switch(self.rct.menu_nav[1])
            self.rct.deleteReports()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
