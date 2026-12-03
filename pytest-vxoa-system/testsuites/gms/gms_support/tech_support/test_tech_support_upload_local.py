import pytest
from api.common.gms_dependency import *
import os

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.tech_support,
    pytest.mark.test_tech_support_upload_local
]
class TestTechSupportUploadLocal(unittest.TestCase):
    """
    Verify 'Upload from My Computer' works correctly in Tech Support tab
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.gms_w = Sel().getCurrentWindow()
        
    def test_TechSupportUploadLocal(self):
        ts = TechSupport()
        el = ts.be.el['gms_tech_support']
        menu = Menu()
        menu.open(ts.menu_nav[0],ts.menu_nav[1])
        self.step.genStep("Click '%s' link" % el['link advanced'])
        ts.be.link(ui_name=el['link advanced']).click(1)
        
        self.step.genStep("Click '%s' link and verify the dialog" % el['link ext_upload_from_local'])
        ts.be.link(ui_name=el['link ext_upload_from_local']).click(1)
        assert_true(ts.be.icon(attr=el['icon dialog']).is_displayed())
        assert_true(ts.be.button(ui_name=el['button close']).is_enabled())
        assert_false(ts.be.button(ui_name=el['button upload']).is_enabled())
        
        self.step.genStep("Input case information")
        case_id = genRandomChar('alphabet', 8)
        case_number = self.drive_data['case_number'][0] % case_id
        desc = self.drive_data['description'][0] % case_id
        txt_name = "%s.txt" % case_number
        zip_name = "%s.zip" % case_number
        self.zip_file = "/tmp/%s" % zip_name
        ts.genZipFile(self.zip_file, txt_name, desc)
        ts.be.inputbox(ui_name=el['inputbox case_number']).set(case_number)
        ts.be.textarea(ui_name=el['textarea description']).set(desc)
        ts.be.uploadfile(comment="Upload a zip file").set(self.zip_file)
        
        self.step.genStep("Click '%s' button" % el['button upload'])
        ts.be.button(ui_name=el['button upload']).click()
        
        self.step.genStep("Wait for the Progress Bar")
        ts.waitProgressBar()
        
        self.step.genStep("Verify the successful message")
        assert_true(ts.be.icon(attr=ts.be.el['common_element']['icon global_msg']).is_displayed())
        msg = ts.be.icon(attr=ts.be.el['common_element']['icon global_msg']).text
        self.step.genInfo("Successful message: %s" % msg)
        assert_equal(msg, el['text upload_local_msg'] % zip_name)
        
        Sel().switchWindow(Sel().openNewWindow())
        case_info = ts.getCaseInfo()
        self.step.genInfo("Case Info: %s" % case_info)
        assert_equal(case_info['desc'], desc)
        assert_equal(case_info['casenum'], "Case %s" % case_number)
        assert_equal(case_info['filename'], zip_name)
        file_info = ts.getFileInfo(case_info['filename'])
        self.step.genInfo("Files Info: %s" % file_info)
        assert_true([x for x in file_info if txt_name in x])
        
    def tearDown(self):
        try:
            if os.path.isfile(self.zip_file):
                os.remove(self.zip_file)
            Sel().switchWindow(self.gms_w)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
