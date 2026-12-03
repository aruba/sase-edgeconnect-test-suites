import pytest
from api.common.gms_dependency import *
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsessionmgmt,
    pytest.mark.test_tgsessionmgmt_validations
]
class TestTGSessionMgmtValidations(unittest.TestCase):
    """
    Validations for session management template
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.el = self.tg.be.el['gms_templates_session_mgmt']
        
    def test_TGSessionMgmtValidations(self):
        self.step.genStep("Switch to '%s' template" % self.tg.be.el['gms_templates']['link tn_session_mgmt'])
        self.tg.switchTemplate(self.tg.be.el['gms_templates']['link tn_session_mgmt'])
        valid_ranges = self.drive_data['ranges']
        auto_logout = negValue("number", valid_range=[0, int(valid_ranges[0])], allow_null=True)
        max_session = negValue("number", valid_range=[int(valid_ranges[1]), int(valid_ranges[2])])
        otherValue = self.drive_data['invalid_values']
        for i in range(len(otherValue)-1):
            auto_logout.append(otherValue[i])
            max_session.append(otherValue[i])

        self.step.genInfo("AutoLogout element is '%s' ." % auto_logout)
        self.step.genInfo("MaxSession element is '%s' ." % max_session)

        self.step.genStep("Input invalid values %s to 'Auto Logout'and Verify that Error message is displayed." % auto_logout)
        for i in auto_logout:
            self.tg.be.inputbox(ui_name=self.el['inputbox auto_logout'], axes="following-sibling", ignore_hidden=True).set(str(i) + '\ue007')
            self.step.genInfo("Verify error message is diplayed when input '%s' to Auto Logout." % i)
            assert_true(self.tg.be.text(ui_name=self.el['text error_msg_auto_logout']).is_displayed(), "No error message is diplayed when input '%s' to Auto Logout." % i)
        self.tg.be.inputbox(ui_name=self.el['inputbox auto_logout'], axes="following-sibling", ignore_hidden=True).set(valid_ranges[0])
        self.step.genStep("Input invalid values %s to 'Max Session'and Verify that Error message is displayed." % max_session)
        for i in max_session:
            self.tg.be.inputbox(ui_name=self.el['inputbox max_session'], axes="following-sibling", ignore_hidden=True).set(str(i) + '\ue007')
            self.step.genInfo("Verify error message is diplayed when input '%s' to Max session." % i)
            assert_true(self.tg.be.text(ui_name=self.el['text error_msg_max_session']).is_displayed(), "No error message is diplayed when input '%s' to Max session." % i)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
