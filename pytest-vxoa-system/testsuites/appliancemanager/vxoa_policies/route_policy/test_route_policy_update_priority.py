import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.TestRoutePolicyUpdatePriority
]
class TestRoutePolicyUpdatePriority(unittest.TestCase):
    """
    Verify that priority field can be edited to take any value between 1-65534
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.route = Route()
        self.el = self.route.be.el['vxoa_conf_route_policy']
        self.route.tb(index=self.el['table hdr_prio'])
        self.route.tb.delete()
        self.route.be.button(ui_name=self.route.ens['button apply']).click()
        self.route.waitWaitingDialogInvisiable()
    
    def test_RoutePolicyUpdatePriority(self):
        self.step.genStep("Add 3 Route Policy entries with different priority between 1-65534 set")
        values = random.sample(list(range(1, 65535)), 3)
        exp_vals = self.route.tb.data([self.el['table hdr_prio']])
        for val in values:
            self.route.be.button(ui_name=self.route.ens['button add_rule']).click()
            self.route.tb.set(value={self.el['table hdr_prio']:val})
            exp_vals.append([str(val)])
        
        self.step.genStep("Click Apply button")
        self.route.be.button(ui_name=self.route.ens['button apply']).click()
        self.route.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify priorities are set correctly via Rest API")
        rest_data = self.route.parseRouteRest(applianceGet(RestURL.ROUTE_MAPS))
        rest = selColumns(rest_data[rest_data["Active Map"]], [0])
        self.step.genInfo("Exp: %s, act: %s" % (exp_vals, rest))
        assert_true(assertRecordsEqual(exp_vals, rest))
        
    def tearDown(self):
        try:
            self.route.tb.delete()
            self.route.be.button(ui_name=self.route.ens['button apply']).click()
            self.route.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
