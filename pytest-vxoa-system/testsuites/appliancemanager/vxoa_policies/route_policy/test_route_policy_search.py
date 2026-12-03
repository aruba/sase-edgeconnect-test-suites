import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.TestRoutePolicySearch
]
class TestRoutePolicySearch(unittest.TestCase):
    """
    Verify the function of 'Search' works well.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.route = Route()
        self.route.delAllRules()
    
    def test_RoutePolicySearch(self):
        self.els = dict(list(self.route.ens.items()) + list(self.route.be.el["vxoa_conf_route_policy"].items()))
        scope = list(range(1, 65535))
        values = random.sample(set(scope), 3)
        self.step.genStep("Create 3 rules with priority as %s" % values)
        self.route.be.button(ui_name=self.els['button add_rule']).click()
        self.route.tb.set(value={self.els['table hdr_prio']:values[0]})
        self.route.be.button(ui_name=self.els['button add_rule']).click()
        self.route.tb.set(value={self.els['table hdr_prio']:values[1]})
        self.route.be.button(ui_name=self.els['button add_rule']).click()
        self.route.tb.set(value={self.els['table hdr_prio']:values[2]})
        self.route.be.button(ui_name=self.els['button apply']).click()
        self.route.waitWaitingDialogInvisiable()
        
        self.step.genStep("Search string: %s" % values[1])
        self.route.be.inputbox(ui_name=self.els['inputbox def_search']).set(values[1])
        
        self.step.genStep("Verify only the rule with specified string is displayed")
        table_data = self.route.tb.data()
        time.sleep(2)
        assert_equal(len(table_data), 1)
        assert_equal(table_data[0][0],str(values[1]))
        
    def tearDown(self):
        try:
            self.route.be.inputbox(ui_name=self.els['inputbox def_search']).set('\ue003')
            self.route.tb.delete()
            self.route.be.button(ui_name=self.els['button apply']).click()
            self.route.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
