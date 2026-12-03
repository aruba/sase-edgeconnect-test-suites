import pytest
from api.common.gms_dependency import *
import re

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.tech_support,
    pytest.mark.test_tech_support_upload_select
]
class TestTechSupportUploadSelect(unittest.TestCase):
    """
    Verify button 'Upload Selection to Support' works correctly in Tech Support tab
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        tree = DynaTree()
        tree.select(tree.getAppliances()[0])
        self.gms_w = Sel().getCurrentWindow()
        
    def test_TechSupportUploadSelect(self):
        ts = TechSupport()
        el = ts.be.el['gms_tech_support']
        menu = Menu()
        menu.open(ts.menu_nav[0],ts.menu_nav[1])
        self.step.genStep("Select an entry in the table")
        ts.tb(index=el['table hdr_file'])
        table = ts.tb.data(columns=[el['table hdr_file']])
        selected_file = table[-1][0]
        ts.tb.select(row=selected_file, column=el['table hdr_file'])
        
        self.step.genStep("Verify buttons status")
        assert_true(ts.be.button(ui_name=el['button upload_selection']).is_enabled())
        assert_true(ts.be.button(ui_name=el['button download_selection']).is_enabled())
        
        self.step.genStep("Click '%s' button and verify the dialog" % el['button upload_selection'])
        ts.be.button(ui_name=el['button upload_selection']).click(1)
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
        assert_equal(len([x for x in file_info if selected_file in x]), 1)
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_w)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
