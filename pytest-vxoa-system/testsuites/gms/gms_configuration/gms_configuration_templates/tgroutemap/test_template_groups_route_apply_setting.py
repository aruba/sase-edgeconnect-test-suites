import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgroutemap,
    pytest.mark.test_template_groups_route_apply_setting,
    pytest.mark.sanity_test
]
class TestTemplateGroupsRouteApplySetting(unittest.TestCase):
    """
    Verify function of applying template group settings to appliances--Route Map.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_TemplateGroupsRouteApplySetting(self):
        self.step.genStep("Select the other appliance of testbed.")
        app = ApMgmGlobals.getAppliance()
        test_app = app['mgmt_addr'] + ' ' + '(' + app['name'].upper() + ')'
        DynaTree().select(test_app)
        el = self.tg.be.el['gms_templates_route_policies']
        self.step.genStep("Create a new template group")
        groupname = genRandomChar("alphabet", 8)
        self.tg.addTempGroup(groupname)
        
        self.template = self.tg.el['link tn_route_policies']
        self.step.genStep("Switch to '%s'." % self.template)
        self.tg.switchTemplate(self.template)
        
        self.step.genStep("Add a new rule.")
        self.tg.be.button(ui_name=el['button add_rule']).click(1)
        priority = random.randint(1000, 9999)
        mc = 'Protocol tcp,  Source IP/Subnet %s/32' % genIpAddr()[0]
        self.tg.tb.set(value={el['table match_criteria']:mc, el['table priority']:priority})
        
        self.step.genStep("Save and apply the settings of template %s" % self.template)
        assert_equal(self.drive_data['success_prompt'][0], self.tg.applyTemp(self.template)[app['name'].upper()][self.template])

        self.step.genStep("Get data that user defined by REST URL")
        expect_data = self.tg.tb.data(columns='',included=False)
        self.step.genInfo('The expect data are %s' % expect_data)
        
        rest_data = self.tg.parseRouteRest(applianceGet(RestURL.ROUTE_MAPS))
        self.step.genInfo('Rest URL data: %s' % rest_data)
        
        self.step.genStep("Verify the data are right.")
        assert_true(expect_data[0] in rest_data['map1'])
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            self.tg.applyTemp(self.template)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
