import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_user_defined_apps,
    pytest.mark.TestTGApplyUserAppsSetting,
    pytest.mark.sanity_test
]
class TestTGApplyUserAppsSetting(unittest.TestCase):
    """
    Verify function of applying template group settings to appliances--User Defined Apps.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_TGApplyUserAppsSetting(self):
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.step.genStep("Select one appliance")
        app = ApMgmGlobals.getAppliance()
        tree = DynaTree()
        tree.select("%s (%s)" % (app['mgmt_addr'], app['name'].upper()))
        
        self.step.genStep("Create a new template group")
        groupname = genRandomChar("alphabet", 8)
        self.tg.addTempGroup(groupname)
        
        template = self.tg.el['link tn_uda']
        self.step.genStep("Switch to '%s'." % template)
        self.tg.switchTemplate(template)
        
        self.step.genStep("Save new settings")
        self.tg.be.button(ui_name=self.tg.be.el['gms_templates_uda']['button add_rule']).click()
        expect_user_app = {'1000':{'dst_port_range':'0', 'src_port_range':'0', 'name':'app1000', 'proto':'ip', 'src_ip_range':'0.0.0.0/0', 'self':1000, 'vlan':'any', 'dst_ip_range':'0.0.0.0/0', 'dscp':'any', 'ipver':'ipv4'}}
        
        self.step.genStep("Apply the template %s" % template)
        apply_msg = self.tg.applyTemp(template)
        assert_equal(self.tg.be.el["gms_templates_uda"]["text apply_msg"], apply_msg[app['name'].upper()][template])
        
        self.step.genStep("Verify new settings by rest api")
        app1_rest = applianceGet(RestURL.USER_APPS)
        del app1_rest['1000']['id']
        assert_equal(app1_rest, expect_user_app)
        
    def tearDown(self):
        try:
            self.step.genStep("Restore settings")
            self.tg.delTempGroup()
            self.tg.applyTemp(self.tg.el['link tn_uda'])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
