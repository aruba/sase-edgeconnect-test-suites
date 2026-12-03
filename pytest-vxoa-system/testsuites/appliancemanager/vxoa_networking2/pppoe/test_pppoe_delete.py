import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.pppoe,
    pytest.mark.test_pppoe_delete
]
class TestPppoeDelete(unittest.TestCase):
    """
    VXOA-28204  [VXOA-Configuration-PPPoE]Verify delete button work well
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfPppoe()

    def test_pppoeDelete(self):
        self.step.genStep("Delete the testing data")
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)
        self.page.waitWaitingDialogInvisiable()
        time.sleep(3)

        for i in ['0','1','2']:
            self.step.genStep("Click the 'Add' button")
            self.page.be.button(ui_name=self.page.el['button def_add']).click(2)
            self.step.genStep("Configure the testing data, and then click the apply button")
            self.page.be.select(ui_name=self.page.el['select a_p_pppoe_name'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(i)
            self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_user_name'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(genRandomChar(str_type = "alphabet",length=5))
            self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_password'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(genRandomChar(str_type = "alphabet",length=5))
            self.page.be.button(ui_name=self.page.el['button a_p_add'], section=self.page.el['text a_p_add_pppoe']).click(2)
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)
            self.page.waitWaitingDialogInvisiable()
            time.sleep(3)

        self.step.genStep("Delete the testing data")
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)
        self.page.waitWaitingDialogInvisiable()

        self.step.genStep("Verify the UI data is empty")
        ui_data = self.page.tb.data(columns = [self.page.el['table def_pppoe'],self.page.el['table def_ethernet_device']])
        self.step.genInfo("ui_data===%s" %ui_data)
        assert_equal(ui_data,[])

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
