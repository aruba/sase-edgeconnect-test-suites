import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_optimization_map,
    pytest.mark.test_template_groups_opt_apply_setting,
    pytest.mark.sanity_test
]
class TestTemplateGroupsOptApplySetting(unittest.TestCase):
    """
    Verify function of applying template group settings to appliances--Optimization Map.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tg_el = self.tg.be.el["gms_templates"]
        self.el = self.tg.be.el["gms_templates_opt_policies"]
        
    def test_TemplateGroupsOptApplySetting(self):
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        
        self.temp = self.tg_el["link tn_opt_policies"]
        self.step.genStep("Switch to '%s' template" % self.temp)
        self.tg.switchTemplate(self.temp)
        
        self.step.genStep("Add a new rule.")
        self.tg.be.button(ui_name=self.el['button add_rule']).click(1)
        self.tg.tb.set(value={self.el['table match_criteria']:'Protocol tcp,  Source IP/Subnet %s/32' % genIpAddr()[0]})

        self.step.genStep("Select the other appliance of testbed.")
        test_app = ApMgmGlobals.getAppliance()
        app_name = test_app['mgmt_addr'] + ' ' + '(' + test_app['name'].upper() + ')'
        DynaTree().select(app_name)
        
        self.step.genStep("Save and apply the settings of template %s" % self.temp)
        assert_equal(self.drive_data["success_prompt"][0], self.tg.applyTemp(self.temp)[test_app['name'].upper()][self.temp])
        
        self.step.genStep("Get apps that user defined by REST URL")
        expect_data = self.tg.tb.data(columns=[self.el['table tcp_accel_details'],''],included=False)
        self.step.genInfo('The expect data are %s' % expect_data)
        
        real_user_apps = self.tg.parseOptRest(applianceGet(RestURL.OPTIMIZATION_MAPS))
        self.step.genInfo('%s' % real_user_apps)

        self.step.genStep("Verify the new rule is applied to appliance")
        assert_true(expect_data[0] in real_user_apps['map1'])
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            self.tg.applyTemp(self.temp)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
