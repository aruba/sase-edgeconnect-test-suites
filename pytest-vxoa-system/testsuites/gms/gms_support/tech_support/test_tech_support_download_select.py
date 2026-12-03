import pytest
from api.common.gms_dependency import *
import re

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.tech_support,
    pytest.mark.test_tech_support_download_select
]
class TestTechSupportDownloadSelect(unittest.TestCase):
    """
    Verify button 'Download Selection to My Computer' works correctly in Tech Support tab
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        tree = DynaTree()
        tree.select(tree.getAppliances()[0])
        self.sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
        
    def test_TechSupportDownloadSelect(self):
        for sp in GmsTestGlobals.getTestbed().SPs():
            spsession = ApplianceSession(sp)
            removeDumpFile(spsession, 'log', '*.gz')
            removeDumpFile(spsession, 'log', 'node[1-9]*')
            spsession.close()
        ts = TechSupport()
        el = ts.be.el['gms_tech_support']
        menu = Menu()
        menu.open(ts.menu_nav[0],ts.menu_nav[1])
        self.step.genStep("Select an entry in the table")
        ts.tb(index=el['table hdr_file'])
        table = ts.tb.data(columns=[el['table hdr_file']])
        selected_file = table[-1][0]
        ts.tb.select(row=selected_file, column=el['table hdr_file'])
        self.step.genInfo("Selected file: %s" % selected_file)
        
        self.step.genStep("Verify buttons status")
        assert_true(ts.be.button(ui_name=el['button upload_selection']).is_enabled())
        assert_true(ts.be.button(ui_name=el['button download_selection']).is_enabled())
        
        self.step.genStep("Click '%s' button" % el['button download_selection'])
        ts.be.button(ui_name=el['button download_selection']).click()
        
        self.step.genStep("Wait for the Progress Bar")
        ts.waitProgressBar()
        
        self.step.genStep("Verify the successful message")
        assert_true(ts.be.icon(attr=ts.be.el['common_element']['icon global_msg']).is_displayed())
        msg = ts.be.icon(attr=ts.be.el['common_element']['icon global_msg']).text
        download_file = re.findall(r' to (.*)', msg)[0]
        
        self.step.genStep("Verify the downloaded file")
        time.sleep(60)
        sel_files = self.sel_session.execute(self.drive_data['ls_down_file'][0]).split()
        self.step.genInfo("File on Selenium Server: %s" % sel_files)
        assert_true(download_file in sel_files)
        test_msg = self.sel_session.execute(self.drive_data['test_zip_file'][0] % download_file)
        self.step.genInfo("Message for testing zip file: %s" % test_msg)
        assert_true('No errors detected' in test_msg)
        files_zip = self.sel_session.execute(self.drive_data['get_zip_info'][0] % download_file)
        self.step.genInfo("File list in the zip file: %s" % files_zip)
        assert_true(selected_file in files_zip)
        
    def tearDown(self):
        try:
            self.sel_session.execute(self.drive_data['rm_down_file'][0])
            self.sel_session.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
