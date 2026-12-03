import pytest
from api.common.gms_dependency import *
import re
import session

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.tech_support,
    pytest.mark.test_tech_support_upload_gms
]
class TestTechSupportUploadGms(unittest.TestCase):
    """
    Verify 'Upload GMS Files to Support' works correctly in Tech Support tab
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.gms_w = Sel().getCurrentWindow()
        self.gms_session = session.Traffic_Generator(GmsTestGlobals.getGMSHost())
        
    def test_TechSupportUploadGms(self):
        ts = TechSupport()
        el = ts.be.el['gms_tech_support']
        menu = Menu()
        menu.open(ts.menu_nav[0],ts.menu_nav[1])
        self.step.genStep("Click '%s' link" % el['link advanced'])
        ts.be.link(ui_name=el['link advanced']).click(1)
        
        self.step.genStep("Click '%s' link and verify the dialog" % el['link ext_upload_from_gms'])
        ts.be.link(ui_name=el['link ext_upload_from_gms']).click(1)
        assert_true(ts.be.icon(attr=el['icon dialog']).is_displayed())
        assert_true(ts.be.button(ui_name=el['button close']).is_enabled())
        assert_false(ts.be.button(ui_name=el['button upload']).is_enabled())
        
        self.step.genStep("Input case information")
        case_id = genRandomChar('alphabet', 8)
        case_number = self.drive_data['case_number'][0] % case_id
        desc = self.drive_data['description'][0] % case_id
        ts.be.inputbox(ui_name=el['inputbox case_number']).set(case_number)
        ts.be.textarea(ui_name=el['textarea description']).set(desc)
        
        self.step.genStep("Click '%s' button" % el['button upload'])
        ts.be.button(ui_name=el['button upload']).click()
        
        self.step.genStep("Wait for the Progress Bar")
        ts.waitProgressBar()
        
        self.step.genStep("Verify the successful message")
        assert_true(ts.be.icon(attr=ts.be.el['common_element']['icon global_msg']).is_displayed())
        msg = ts.be.icon(attr=ts.be.el['common_element']['icon global_msg']).text
        self.step.genInfo("global_msg: %s" % msg)
        upload_file = re.findall(r' file (.*) to ', msg)[0]
        
        self.step.genStep("Verify the uploaded file")
        Sel().switchWindow(Sel().openNewWindow())
        case_info = ts.getCaseInfo()
        self.step.genInfo("Case Info: %s" % case_info)
        assert_equal(case_info['desc'], desc)
        assert_equal(case_info['casenum'], "Case %s" % case_number)
        assert_equal(case_info['filename'], upload_file)
        file_info = ts.getFileInfo(case_info['filename'])
        self.step.genInfo("Files Info: %s" % file_info)
        gms_files = self.gms_session.execute(self.drive_data['ls_gms_file'][0]).split()
        gms_files.remove("httpd")
        gms_files.extend(self.gms_session.execute(self.drive_data['ls_gms_file'][1]).split())
        self.step.genInfo("Files in GMS: %s" % gms_files)
        for gms_file in gms_files:
            assert_true([x for x in file_info if gms_file in x])
        
    def tearDown(self):
        try:
            self.gms_session.close()
            Sel().switchWindow(self.gms_w)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
