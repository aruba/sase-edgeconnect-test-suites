import pytest
from api.common.apmgm_dependency import *
import re

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.pppoe,
    pytest.mark.test_pppoe_monitoruser,
    pytest.mark.monitoruser
]
class TestPppoeMonitorUser(unittest.TestCase):
    """
    VXOA-28210 [VXOA-Configuration-PPPoE]Verify monitor user can not apply any changes to PPPoE page
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitoruser"][0], self.drive_data["monitoruser"][1]))
        self.page = ConfPppoe()
    
    def test_pppoeMonitorUser(self):
        self.step.genStep("Configure the testing data, and then click the apply button")
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_add']).click(2)
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_user_name'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(genRandomChar(str_type = "alphabet",length=5))
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_password'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(genRandomChar(str_type = "alphabet",length=5))
        self.page.be.button(ui_name=self.page.el['button a_p_add'], section=self.page.el['text a_p_add_pppoe']).click(2)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)

        self.step.genStep("Verify the prompt message: '%s'." % self.page.be.el['common_element']['text no_permission'])
        save_text = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg']).text
        assert_equal(self.page.be.el['common_element']['text no_permission'], save_text)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
