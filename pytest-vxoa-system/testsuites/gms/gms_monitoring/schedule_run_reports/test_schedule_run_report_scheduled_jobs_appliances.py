import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_report_scheduled_jobs_appliances,
    pytest.mark.sanity_test
]
class TestReportScheduledJobsAppliances(unittest.TestCase):
    """
    Verify scheduled job "Appliance IP" will be updated after modifying report "Appliances in Report"
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.sjt = ScheduledJobsTab()
        self.rct = ReportConfTab()
        self.tabnav = TabNav()
        self.menu = Menu()
        self.menu.open(self.sjt.menu_nav[0], self.sjt.menu_nav[1])
        self.menu.open(self.rct.menu_nav[0], self.rct.menu_nav[1])
        self.rct.waitWaitingDialogInvisiable()
    
    def __selectAndVerifyApps(self, select=True):
        for app in self.apps:
            self.rct.be.select(ui_name=self.rct.el['select def_reports']).set(self.name)
            if select:
                self.step.genStep('Select app from tree: %s.' % app)
                self.tree.select("%s (%s)" % (app[0], app[1]))
                self.sel_apps.append("%s(%s)" % (app[0], app[1]))
            else:
                self.step.genStep('Deselect app from tree: %s.' % app)
                self.tree.disselect("%s (%s)" % (app[0], app[1]))
                self.sel_apps.remove("%s(%s)" % (app[0], app[1]))
            self.rct.be.button(ui_name=self.rct.el['button def_use_tree_sel']).click()
            self.step.genStep('Save the report.')
            self.rct.be.button(ui_name=self.rct.el['button def_save']).click(2)
            self.rct.waitWaitingDialogInvisiable()
            exp_job = [','.join(sorted(self.sel_apps)) if self.sel_apps else self.re_apps,self.name]
            self.step.genStep('Navigate to Scheduled Jobs tab.')
            self.tabnav.switch(self.sjt.menu_nav[1])
            self.step.genStep('Click on Refresh button.')
            self.sjt.be.button(ui_name=self.sjt.el['button def_refresh']).click()
            self.sjt.waitProgressBarInvisiable()
            ui = self.sjt.tb.data([self.sjt.el['table appliances'], self.sjt.el['table description']], True)
            self.step.genStep('Verify expected job is displayed: %s.' % exp_job)
            assert_true(exp_job in ui)
            self.tabnav.switch(self.rct.menu_nav[1])
            self.rct.waitWaitingDialogInvisiable()
    
    def test_ReportScheduledJobsAppliances(self):
        self.step.genStep('Create a report.')
        self.name = genRandomChar('alphabet', 8)
        self.rct.createReport(self.name)
        self.tree = DynaTree()
        self.apps = self.tree.getAppIPName()
        self.step.genInfo("the ip and name:%s" % self.apps)
        self.sel_apps = []
        self.mi_apps = []
        self.step.genStep("get the ip and name from tree")
        for data in self.apps:
            self.mi_apps.append("%s(%s)" % (data[0], data[1]))
        self.re_apps = ','.join(sorted(self.mi_apps))
        
        self.__selectAndVerifyApps(True)
        self.__selectAndVerifyApps(False)
        
    def tearDown(self):
        try:
            TabNav().switch(self.rct.menu_nav[1])
            self.rct.deleteReports()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
