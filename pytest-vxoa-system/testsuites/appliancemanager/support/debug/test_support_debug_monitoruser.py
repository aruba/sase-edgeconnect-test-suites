import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.debugfiles,
    pytest.mark.test_support_debug_monitoruser,
    pytest.mark.monitoruser
]
class TestDebugFilesMonitorUser(unittest.TestCase):
    """
    Verify web page 'Debug Files' works well in monitor mode. 
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data['monitor_user'][0], self.drive_data['monitor_user'][1]))
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        generateDumpFile(self.spsession, 'tcpdump', name = "tcpdump_%s.pcap" % genRandomChar('alphabet', 8))
        
    def test_DebugFilesMonitorUser(self):
        self.page = SupportDebug()
        self.step.genStep("Switch file type view to %s" % self.page.el['button def_view_tcpdump'])
        self.page.be.button(ui_name=self.page.el['button def_view_tcpdump']).click(1)
        msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'])
        self.step.genStep("Verify monitor user can not delete file")
        orig_table = self.page.tb.data(columns=[self.page.el['table file_type'],self.page.el['table file_name']])
        self.page.tb.delete(row=orig_table[0][1])
        self.page.be.button(ui_name=self.page.el['button delete'], section=self.page.el['section confirm_dialog']).click(1)
        self.page.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.page.be.el['common_element']['text no_permission'])
        self.page.be.icon(attr=self.page.be.el['common_element']['icon delete_icon'], section=msg_bar.xpath).click(1)
        new_table = self.page.tb.data(columns=[self.page.el['table file_type'],self.page.el['table file_name']])
        assert_true(assertRecordsEqual(orig_table, new_table))
        self.step.genStep("Verify monitor user can not download file")
        self.page.be.button(ui_name=self.page.el['button def_download']).click(1)
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.page.be.el['common_element']['text no_permission'])
        self.page.be.icon(attr=self.page.be.el['common_element']['icon delete_icon'], section=msg_bar.xpath).click(1)
        self.step.genStep("Verify monitor user can not generate sys dump")
        self.page.be.button(ui_name=self.page.el['button def_gen_sysdump']).click()
        self.page.be.button(ui_name=self.page.el['button ok'], section=self.page.el['section confirm_dialog'], ignore_hidden=True).click(1)
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.page.be.el['common_element']['text no_permission'])
        self.page.be.icon(attr=self.page.be.el['common_element']['icon delete_icon'], section=msg_bar.xpath).click(1)
        
    def tearDown(self):
        try:
            removeDumpFile(self.spsession, 'tcpdump', '*')
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
