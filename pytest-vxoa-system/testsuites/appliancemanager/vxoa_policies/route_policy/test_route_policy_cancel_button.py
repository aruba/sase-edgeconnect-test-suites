import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.TestRoutePolicyCancelButton
]
class TestRoutePolicyCancelButton(unittest.TestCase):
    """
    Verify the function of button 'Cancel' works well.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.route = Route()
    
    def test_RoutePolicyCancelButton(self):
        self.els = dict(list(self.route.ens.items()) + list(self.route.be.el["vxoa_conf_route_policy"].items()))
        self.step.genStep("Verify the default status of Cancel button")
        assert_false(self.route.be.icon(attr=self.els["icon cancel"]).is_enabled())
        
        self.step.genStep("Add a new rule and apply it.")
        self.route.tb.delete()
        pri = str(random.randint(1,11))
        self.route.be.button(ui_name=self.els['button add_rule']).click()
        self.route.tb.set(value={self.els['table hdr_prio']:pri})
        self.route.be.button(ui_name=self.els['button apply']).click()
        self.route.waitWaitingDialogInvisiable()
        orig_data = self.route.tb.data()
        
        self.step.genStep("Change the new rule settings but not apply it.")
        self.route.tb.select(row=pri, column=self.els['table hdr_prio'])
        self.route.tb.set(value={self.els['table hdr_prio']:random.randint(11,65534)})
        self.route.tb.select(row=1, column=self.route.el['table hdr_dest'])
        els = self.route.be.el['vxoa_conf_route_policy']
        sec_action = self.route.be.icon(attr=els['icon act_dialog']).xpath
        self.route.be.select(ui_name=els['select set_dest'], section=sec_action, num=2).set('drop')
        self.route.be.button(ui_name=els['button set_save'], section=sec_action).click(1)

        self.step.genStep("Verify the status of button 'Cancel' is enabled.")
        assert_true(self.route.be.icon(attr=self.els["icon cancel"]).is_enabled())
        
        self.step.genStep("Click button 'Cancel'.")
        self.route.be.icon(attr=self.els["icon cancel"]).click()
        
        self.step.genStep("Verify the changes of the new rule have been recovered, but the new rule is not removed from the map table.")
        assert_true(assertRecordsEqual(orig_data, self.route.tb.data()))
        
    def tearDown(self):
        try:
            self.route.tb.delete()
            self.route.be.button(ui_name=self.els['button apply']).click()
            self.route.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
