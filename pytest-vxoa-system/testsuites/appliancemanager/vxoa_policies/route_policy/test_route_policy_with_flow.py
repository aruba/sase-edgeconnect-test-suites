import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.TestRoutePolicyWithFlow
]
class TestRoutePolicyWithFlow(unittest.TestCase):
    """
    Verify the flow uses the confgured route policy correctly
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.route = Route()
            
    def test_routePolicyWithFlow(self):
        self.step.genStep("Add a Route Policy entry")
        self.route.tb.delete()
        self.route.be.button(ui_name=self.route.ens['button add_rule']).click()
        self.route.tb.select(row=1, column=self.route.el['table hdr_dest'])
        els = self.route.be.el['vxoa_conf_route_policy']
        sec_action = self.route.be.icon(attr=els['icon act_dialog']).xpath
        self.route.be.select(ui_name=els['select set_dest'], section=sec_action, num=2).set(self.drive_data["tunnel"][0])
        self.route.be.button(ui_name=els['button set_save'], section=sec_action).click(1)
        self.route.be.button(ui_name=self.route.ens['button apply']).click()
        self.route.waitWaitingDialogInvisiable()
        
        self.step.genStep("Generate a TCP flow")
        self.tgnfos = createAllTgInfos()
        sshLogin(self.tgnfos[0], self.tgnfos[1])
        
        self.step.genStep("Navigate to Monitoring - Current Flows page")
        cf = CurrentFlows()
        
        self.step.genStep("Verify the expected flow is displayed in the table")
        cf.verifyCurrFlowsCount(expected=1)
        exp_entry = ['Ssh', 'pass-through (BRIDGE)']
        act_entry = cf.tb.data(columns=[cf.el['table def_application'],cf.el['table def_ob_tunnel']])
        assert_true(exp_entry in act_entry)
        
    def tearDown(self):
        try:
            clearAllTgInfos(self.tgnfos)
            self.route.menu.select()
            self.route.tb.delete()
            self.route.be.button(ui_name=self.route.ens['button apply']).click()
            self.route.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
