import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.tech_support,
    pytest.mark.test_tech_support_create_case,
    pytest.mark.sanity_test
]
class TestTechSupportCreateCase(unittest.TestCase):
    """
    Verify the user can create a case with Ecorg support in Tech Support tab
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        tree = DynaTree()
        self.ipname = tree.getAppIPName()[0]
        tree.select("%s (%s)" % (self.ipname[0], self.ipname[1]))
        self.gms_w = Sel().getCurrentWindow()
        
    def test_TechSupportCreateCase(self):
        ts = TechSupport()
        el = ts.be.el['gms_tech_support']
        menu = Menu()
        menu.open(ts.menu_nav[0],ts.menu_nav[1])
        self.step.genStep("Click '%s' link and verify the dialog" % el['link create_case'])
        ts.be.link(ui_name=el['link create_case']).click(1)
        ts.be.link(ui_name=el['link crc_with_sysdump']).click(1)
        assert_true(ts.be.icon(attr=el['icon dialog']).is_displayed())
        priority = ts.be.select(ui_name=el['select case_priority']).value
        assert_equal(priority, el['text default_priority'])
        self.step.genStep("Input case information")
        desc = self.drive_data['description'][0] % genRandomChar('alphabet', 8)
        ts.be.inputbox(ui_name=el['inputbox contact_name'], axes='following-sibling').set(self.drive_data['contact_name'][0])
        ts.be.inputbox(ui_name=el['inputbox contact_email'], axes='following-sibling').set(self.drive_data['contact_email'][0])
        ts.be.inputbox(ui_name=el['inputbox contact_phone']).set(self.drive_data['contact_phone'][0])
        ts.be.textarea(ui_name=el['textarea description']).set(desc)
        self.step.genStep("Click '%s' button" % el['button create'])
        ts.be.button(ui_name=el['button create']).click()
        self.step.genStep("Wait for the Progress Bar")
        ts.waitProgressBar()
        self.step.genStep("Verify the successful message")
        assert_true(ts.be.icon(attr=ts.be.el['common_element']['icon global_msg']).is_displayed())
        self.step.genStep("Verify the uploaded file")
        Sel().switchWindow(Sel().openNewWindow())
        case_info = ts.getCaseInfo()
        self.step.genInfo("Case Info: %s" % case_info)
        assert_equal(case_info['desc'], desc)
        file_info = ts.getFileInfo(case_info['filename'])
        self.step.genInfo("Files Info: %s" % file_info)
        expect_file = 'sysdump-%s-' % self.ipname[1]
        assert_equal(len([x for x in file_info if expect_file in x]), 1)
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_w)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
