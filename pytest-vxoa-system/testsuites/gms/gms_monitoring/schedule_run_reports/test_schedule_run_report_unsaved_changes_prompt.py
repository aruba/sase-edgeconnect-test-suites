import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_report_unsaved_changes_prompt
]
class TestReportUnsavedChangesPrompt(unittest.TestCase):
    """
    Verify prompt dialog is displayed when switching to another tab with unsaved changes
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.rpc = ReportConfTab()
        self.menu = Menu()
        self.menu.open(self.rpc.menu_nav[0], self.rpc.menu_nav[1])
        self.rpc.waitWaitingDialogInvisiable()
        self.tabnav = TabNav()
        self.rpc.createReport(genRandomChar('alphabet', 8))
    
    def __makeChangeSwitchTab(self, change):
        self.step.genStep("Make change to '%s': %s" % (self.rpc.el["checkbox def_atc_app_bw"], change))
        self.rpc.be.checkbox(ui_name=self.rpc.el["checkbox def_atc_app_bw"]).set(change)
        self.step.genStep("Switch to another tab")
        self.tabnav.switch(self.menu.el['link tabs_dashboard'])
    
    def __oprSaveConfigDialog(self, button):
        self.step.genStep("Click '%s' button in Save Configuration dialog" % button)
        assert_true(self.rpc.be.text(ui_name=self.rpc.el["text unsaved_changes_prompt"] % self.rpc.menu_nav[1], section=self.rpc.el["section save_config"]).is_displayed())
        self.rpc.be.button(ui_name=button, section=self.rpc.el["section save_config"]).click()
        
    def __assertions(self, stat):
        assert_equal(self.tabnav.activeTab(), self.rpc.menu_nav[1], "Current tab is changed")
        assert_equal(self.rpc.be.checkbox(ui_name=self.rpc.el["checkbox def_atc_app_bw"]).value, stat, "%s change is canceled" % self.rpc.el["checkbox def_atc_app_bw"])
        time.sleep(5)
        
    def test_reportUnsavedChangesPrompt(self):
        stat = self.rpc.be.checkbox(ui_name=self.rpc.el["checkbox def_atc_app_bw"]).value
        
        self.__makeChangeSwitchTab(not stat)
        self.__oprSaveConfigDialog(self.rpc.el["button discard"])
        self.__assertions(stat)
        
        self.__makeChangeSwitchTab(not stat)
        self.__oprSaveConfigDialog(self.rpc.el["button def_save"])
        self.__assertions(not stat)
        
    def tearDown(self):
        try:
            self.rpc.deleteReports()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
