import pytest
from api.common.gms_dependency import *
import re
import session

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.tech_support,
    pytest.mark.test_tech_support_download_gms
]
class TestTechSupportDownloadGms(unittest.TestCase):
    """
    Verify 'Download GMS Files to My Computer' works correctly in Tech Support tab
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.gms_session = session.Traffic_Generator(GmsTestGlobals.getGMSHost())
        self.sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
        
    def test_TechSupportDownloadGms(self):
        ts = TechSupport()
        el = ts.be.el['gms_tech_support']
        menu = Menu()
        menu.open(ts.menu_nav[0],ts.menu_nav[1])
        self.step.genStep("Click '%s' link" % el['link advanced'])
        ts.be.link(ui_name=el['link advanced']).click(1)
        
        self.step.genStep("Click '%s' link" % el['link ext_download_from_gms'])
        ts.be.link(ui_name=el['link ext_download_from_gms']).click()
        
        self.step.genStep("Wait for the Progress Bar")
        ts.waitProgressBar()
        
        self.step.genStep("Verify the successful message")
        assert_true(ts.be.icon(attr=ts.be.el['common_element']['icon global_msg']).is_displayed())
        msg = ts.be.icon(attr=ts.be.el['common_element']['icon global_msg']).text
        self.step.genInfo("global_msg: %s" % msg)
        download_file = re.findall(r' to (.*)', msg)[0]
        
        self.step.genStep("Verify the downloaded file")
        time.sleep(60)
        sel_files = self.sel_session.execute(self.drive_data['ls_down_file'][0]).split()
        self.step.genInfo("File on Selenium Server: %s" % sel_files)
        assert_true(download_file in sel_files)
        test_msg = self.sel_session.execute(self.drive_data['test_zip_file'][0] % download_file)
        self.step.genInfo("Message for testing zip file: %s" % test_msg)
        assert_true('No errors detected' in test_msg)
        files_zip = self.sel_session.execute(self.drive_data['get_zip_info'][0] % download_file).split('\r\n')
        self.step.genInfo("File list in the zip file: %s" % files_zip)
        gms_files = self.gms_session.execute(self.drive_data['ls_gms_file'][0]).split()
        gms_files.remove("httpd")
        gms_files.extend(self.gms_session.execute(self.drive_data['ls_gms_file'][1]).split())
        self.step.genInfo("Files in GMS: %s" % gms_files)
        for gms_file in gms_files:
            assert_true([x for x in files_zip if gms_file in x])
        
    def tearDown(self):
        try:
            self.gms_session.close()
            self.sel_session.execute(self.drive_data['rm_down_file'][0])
            self.sel_session.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
