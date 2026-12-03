import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.pppoe,
    pytest.mark.test_pppoe_ten_deplyment_interface
]
class TestPppoeTenDeploymentInterface(unittest.TestCase):
    """
    28207  [VXOA-Configuration-PPPoE]Add 10 testing data,these values will be showed in VXOA-Deployment-Router-interface
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfPppoe()

    def test_pppoeTenDeploymentInterface(self):
        self.step.genStep("Delete the testing data")
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)
        self.page.waitWaitingDialogInvisiable()
        time.sleep(3)

        for i in ['0','1','2','3','4','5','6','7','8','9']:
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

        self.step.genStep("Get the deployment['vifs']['pppoe'] rest data.")
        rest_deployment_pppoe = applianceGet(RestURL.DEPLOYMENT)
        self.step.genInfo("rest_deployment_pppoe====%s" %rest_deployment_pppoe)
        assert_equal(rest_deployment_pppoe['vifs']['pppoe'],["ppp0","ppp1","ppp2","ppp3","ppp4","ppp5","ppp6","ppp7","ppp8","ppp9"])

    def tearDown(self):
        try:
            self.step.genStep("Delete the testing data")
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
