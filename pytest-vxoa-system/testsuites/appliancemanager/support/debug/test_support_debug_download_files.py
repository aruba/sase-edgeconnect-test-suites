import pytest
from api.common.apmgm_dependency import *
import re

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.debugfiles,
    pytest.mark.test_support_debug_download_files
]
class TestDebugFilesDownloadFiles(unittest.TestCase):
    """
    sel-632: Verify user can download debug files
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
        
    def test_DebugFilesDownloadFiles(self):
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        generateDumpFile(self.spsession, 'tcpdump', name = "tcpdump_%s.pcap" % genRandomChar('alphabet', 8))
        generateDumpFile(self.spsession, 'tcpdump', name = "tcpdump_%s.pcap" % genRandomChar('alphabet', 8))
        self.page = SupportDebug()
        self.page.be.button(ui_name=self.page.el['button def_view_tcpdump']).click(1)
        file_entries = self.page.tb.data(columns=[self.page.el['table file_type'],self.page.el['table file_name']])
        file_name = [file_entries[0][1],file_entries[1][1]]
        self.step.genStep("Select files %s in the table" % file_name)
        self.page.tb.select(row=file_name)
        self.step.genStep("Verify button '%s' is enabled" % self.page.el['button def_download'])
        assert_true(self.page.be.button(ui_name=self.page.el['button def_download']).is_enabled())
        self.step.genStep("Click '%s' button" % self.page.el['button def_download'])
        self.page.be.button(ui_name=self.page.el['button def_download']).click()
        pbar = self.page.be.icon(attr=self.page.el['icon progress_bar'])
        self.step.genStep("Wait until progress bar disappear")
        self.page.be.wait(30).until(self.page.be.ec.invisibility_of_element_located(pbar.xpath))
        self.step.genStep("Verify the successful message")
        assert_true(self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg']).is_displayed())
        msg = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg']).text
        download_file = re.findall(r'\((.*)\)', msg)[0]
        self.step.genStep("Verify the downloaded file")
        time.sleep(10)
        sel_files = self.sel_session.execute(self.drive_data['ls_down_file'][0]).split()
        self.step.genInfo("File on Selenium Server: %s" % sel_files)
        assert_true(download_file in sel_files)
        files_zip = self.sel_session.execute(self.drive_data['get_zip_info'][0] % download_file)
        self.step.genInfo("File list in the zip file: %s" % files_zip)
        assert_true(file_name[0] in files_zip)
        assert_true(file_name[1] in files_zip)
        
    def tearDown(self):
        try:
            removeDumpFile(self.spsession, 'tcpdump', '*')
            self.spsession.close()
            self.sel_session.execute(self.drive_data['rm_down_file'][0])
            self.sel_session.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
