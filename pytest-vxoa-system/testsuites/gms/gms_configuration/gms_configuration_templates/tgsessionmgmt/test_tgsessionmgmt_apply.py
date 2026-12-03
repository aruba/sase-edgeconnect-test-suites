import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsessionmgmt,
    pytest.mark.test_tgsessionmgmt_apply,
    pytest.mark.sanity_test
]
class TestTGSessionMgmtApply(unittest.TestCase):
    """
    Verify session management template can be applied to appliances
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.el = self.tg.be.el['gms_templates_session_mgmt']
        
    def test_TGSessionMgmtApply(self):
        self.step.genStep("Select all appliances.")
        tree = DynaTree()
        all_apps = tree.getAppIPName()
        tree.select(tree.el['link tree_root'])
        
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        
        self.temp = self.tg.el["link tn_session_mgmt"]
        self.step.genStep("Switch to '%s' template" % self.temp)
        self.tg.switchTemplate(self.temp)
        
        self.step.genStep("Set new values for auto_logout and max_session")
        auto_logout = random.choice(list(range(0,61)))
        max_session = random.choice(list(range(5,51)))
        self.tg.be.inputbox(ui_name=self.el['inputbox auto_logout'], axes="following-sibling", ignore_hidden=True).set(auto_logout)
        self.tg.be.inputbox(ui_name=self.el['inputbox max_session'], axes="following-sibling", ignore_hidden=True).set(max_session)
        
        self.step.genStep("Apply the template %s" % self.temp)
        apply_msg = self.tg.applyTemp(self.temp)
        assert_equal(self.el['text apply_msg'], apply_msg[all_apps[0][1]][self.temp])
        assert_equal(self.el['text apply_msg'], apply_msg[all_apps[1][1]][self.temp])
        
        self.step.genStep("Verify settings are applied to appliances")
        rest_ap1 = applianceGet(RestURL.WEB_CONFIG)
        rest_ap2 = applianceGet(RestURL.WEB_CONFIG, other_app='yes')
        self.step.genInfo("Rest 1: expected: {auto_logout:%s, max_session:%s}. actual: %s" % (auto_logout, max_session, rest_ap1))
        self.step.genInfo("Rest 2: expected: {auto_logout:%s, max_session:%s}. actual: %s" % (auto_logout, max_session, rest_ap2))
        assert_equal(auto_logout * 60, rest_ap1['session_timeout'])
        assert_equal(max_session, rest_ap1['session_max'])
        assert_equal(auto_logout * 60, rest_ap2['session_timeout'])
        assert_equal(max_session, rest_ap2['session_max'])
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            self.tg.applyTemp(self.temp)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
