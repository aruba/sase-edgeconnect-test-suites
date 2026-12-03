import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.debugfiles,
    pytest.mark.test_support_debug_refresh
]
class TestDebugFilesRefresh(unittest.TestCase):
    """
    sel-629: Verify 'Refresh' button works correctly - Debug Files page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        
    def test_DebugFilesRefresh(self):
        self.page = SupportDebug()
        self.step.genStep("Switch file type view to %s" % self.page.el['button def_view_tcpdump'])
        self.page.be.button(ui_name=self.page.el['button def_view_tcpdump']).click(1)
        refresh_text = self.page.el['text refresh_min_msg'] % 2
        self.step.genStep("Sleep 2 minutes and verify text '%s' is displayed" % refresh_text)
        time.sleep(120)
        assert_true(self.page.be.text(ui_name=refresh_text).is_displayed())
        self.step.genStep("Get orignal table data")
        orig_table = self.page.tb.data(columns=[self.page.el['table file_type'],self.page.el['table file_name']])
        self.step.genStep("Generate a file from CLI")
        self.file_name = "tcpdump_%s.pcap" % genRandomChar('alphabet', 8)
        generateDumpFile(self.spsession, 'tcpdump', name=self.file_name)
        self.step.genStep("Verify table data before clicking refresh button")
        before_table = self.page.tb.data(columns=[self.page.el['table file_type'],self.page.el['table file_name']])
        assert_true(assertRecordsEqual(orig_table, before_table))
        self.step.genStep("Click refresh button")
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        self.step.genStep("Verify table data after clicking refresh button")
        after_table = self.page.tb.data(columns=[self.page.el['table file_type'],self.page.el['table file_name']])
        assert_true(assertInserted(before_table, after_table, [[self.page.el['button def_view_tcpdump'], self.file_name]]))
        
    def tearDown(self):
        try:
            removeDumpFile(self.spsession, 'tcpdump', '*')
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
