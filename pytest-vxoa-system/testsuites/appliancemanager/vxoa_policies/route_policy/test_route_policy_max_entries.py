import pytest
from api.common.apmgm_dependency import *
import session

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.test_route_policy_max_entries
]
class TestRoutePolicyMaxEntries(unittest.TestCase):
    """
    Verify only max entries can be added in Route Policy page.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.route = Route()
        if len(self.route.tb.data()) > 1:
            self.route.tb.delete()
            self.route.be.button(ui_name=self.route.ens["button apply"]).click(1)
            self.route.waitWaitingDialogInvisiable()
        self.active_map = self.route.be.select(comment="Select Map").value
        self.__del_maps()
        self.new_map1 = genRandomChar(str_type="alphabet", length=8)
        self.new_map2 = genRandomChar(str_type="alphabet", length=8)
        self.max_entries = applianceGet(RestURL.SCALARS)["maxRouteMapEntries"]
    
    def __del_maps(self):
        maps = self.route.be.select(comment="Select Map").options
        maps.remove(self.active_map)
        for map_del in maps:
            self.route.be.select(comment="Select Map").set(map_del)
            self.route.delMap()
        if maps:
            self.route.be.button(ui_name=self.route.ens["button apply"]).click(1)
            self.route.waitWaitingDialogInvisiable()
    
    def test_RoutePolicyMaxEntries(self):
        els = self.route.be.el["vxoa_conf_route_policy"]
        self.step.genStep("Add %s rules and apply" % self.max_entries)
        self.route.addMap(self.new_map1)
        assert_equal(self.route.getRulesNum()["total"], 0)
        add_btn = self.route.be.button(ui_name=self.route.ens["button add_rule"])
        for i in range(0, self.max_entries):
            add_btn.click()
        assert_equal(self.route.getRulesNum()["total"], self.max_entries)
        self.route.be.button(ui_name=self.route.ens["button apply"]).click(1)
        self.route.waitWaitingDialogInvisiable(timeout=300)
        assert_true(self.route.be.text(ui_name=els["text successful_msg"]).is_displayed())
        
        self.step.genStep("Add one more rule in the same map and apply")
        fail_msg = els["text apply_fail_max_routes"] % self.max_entries
        self.route.be.button(ui_name=self.route.ens["button add_rule"]).click(1)
        actual_msg = Sel().alert("text")
        Sel().alert("cancel")
        assert_equal(fail_msg, actual_msg)
        
        self.step.genStep("Add a rule in the new map and apply")
        self.route.addMap(self.new_map2)
        self.route.be.button(ui_name=self.route.ens["button add_rule"]).click(1)
        actual_msg = Sel().alert("text")
        Sel().alert("cancel")
        assert_equal(fail_msg, actual_msg)
        
    def tearDown(self):
        try:
            sp_sess = ApplianceSession(ApMgmGlobals().getAppliance())
            sp_sess.execute("no route-map %s" % self.new_map1)
            sp_sess.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
