import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.pppoe,
    pytest.mark.test_pppoe_ppp_used_in_deployment_delete
]
class TestPppoePppoUsedInDeploymentDelete(unittest.TestCase):
    """
    VXOA-28211 [VXOA-Configuration-PPPoE] ppp0 has been userd in VXOA-Deployment-Router-interface, ppp0 can be deleted in VXOA-Configuration-PPPoE
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dep = ConfDeployment()
        self.page = ConfPppoe()
        self.old_rest_dict = applianceGet(RestURL.DEPLOYMENT)
        self.old_rest = self.dep.parseRouterRest(self.old_rest_dict)

    def test_pppoePppoUsedInDeploymentDelete(self):
        self.step.genStep("Delete the testing data")
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)
        self.page.waitWaitingDialogInvisiable()
        time.sleep(3)

        self.step.genStep("Click the 'Add' button")
        self.page.be.button(ui_name=self.page.el['button def_add']).click(2)
        self.step.genStep("Configure the testing data, and then click the apply button")
        self.page.be.select(ui_name=self.page.el['select a_p_pppoe_name'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set('0')
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_user_name'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(genRandomChar(str_type = "alphabet",length=5))
        self.page.be.inputbox(ui_name=self.page.el['inputbox a_p_password'], section=self.page.el['text a_p_add_pppoe'],axes="following-sibling").set(genRandomChar(str_type = "alphabet",length=5))
        self.page.be.button(ui_name=self.page.el['button a_p_add'], section=self.page.el['text a_p_add_pppoe']).click(2)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)
        self.page.waitWaitingDialogInvisiable()
        time.sleep(3)

        self.step.genStep("Go to VXOA-Deployment-Router")
        self.dep.menu.select()
        self.step.genStep("Configure an inline router profile with shaping and subinterfaces, ppp0 has been used")
        self.dep.be.button(ui_name=self.dep.el['button def_router'], section=self.dep.be.icon(attr=self.dep.el['icon page_content']).xpath).click()
        prefix1 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        ip1 = "%s.10/24" % prefix1
        self.dep.configRouterInterfaces([[['lan0',ip1,'','',None]],[['ppp0','','','',None,None,None]]])
        self.dep.configIfShaper([self.old_rest_dict['sysConfig']['maxBW']])
        self.step.genStep("Apply deployment")
        self.dep.be.button(ui_name=self.dep.el['button def_apply']).click(2)
        self.dep.waitWaitingDialogInvisiable(60)
        self.step.genStep("ppp0 can be deleted in VXOA-Configuration-PPPoE")
        self.page.menu.select()
        time.sleep(3)
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(2)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            validate = appliancePost(RestURL.DEPLOYMENT_VALIDATE, {'sysConfig':self.old_rest_dict['sysConfig'], 'modeIfs':self.old_rest_dict['modeIfs'], 'dpRoutes':self.old_rest_dict['dpRoutes']})
            if not validate['err']:
                appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.old_rest_dict['sysConfig'], 'modeIfs':self.old_rest_dict['modeIfs'], 'dpRoutes':self.old_rest_dict['dpRoutes']})
