import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgqosmap,
    pytest.mark.test_template_groups_qos_apply_setting,
    pytest.mark.sanity_test
]
class TestTemplateGroupsQoSApplySetting(unittest.TestCase):
    """
    Verify function of applying template group settings to appliances--QoS Map.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_TemplateGroupsQoSApplySetting(self):
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        el = self.tg.be.el['gms_templates_qos_policies']
        self.step.genStep("Create a new template group")
        groupname = genRandomChar("alphabet", 8)
        self.tg.addTempGroup(groupname)

        temp = self.tg.el['link tn_qos_policies']
        self.step.genStep("Switch to '%s'." % temp)
        self.tg.switchTemplate(temp)
        
        self.step.genStep("Add a new rule.")
        priority = random.randint(1000, 9999)
        mc = 'Protocol tcp,  Source IP/Subnet %s/32' % genIpAddr()[0]
        self.tg.be.button(ui_name=el['button add_rule']).click(1)
        self.tg.tb.set(value={el['table match_criteria']:mc, el['table priority']:priority})
        
        self.step.genStep("Save the setting of template %s" % temp)
        self.tg.be.button(ui_name=self.tg.el['button save'],section=self.tg.be.icon(attr=self.tg.el['icon temp_control_panel'],comment='Template control panel').xpath).click(3)

        self.step.genStep("Select the appliance of testbed.")
        test_app = ApMgmGlobals.getAppliance()
        app_name = test_app['mgmt_addr'] + ' ' + '(' + test_app['name'].upper() + ')'
        DynaTree().select(app_name)
        
        self.step.genStep("Apply the template %s" % temp)
        apply_msg = self.tg.applyTemp(temp)
        assert_equal(el['text apply_msg1'], apply_msg[test_app['name'].upper()][temp])
        
        web_data = self.tg.tb.data(columns=[''], included=False)
        self.step.genInfo('The web data: %s' % web_data)
        
        rest_data = self.tg.parseQosRest(applianceGet(RestURL.QOS_MAPS))
        self.step.genInfo('The REST data: %s' % rest_data)
        
        self.step.genStep("Verify the data are right.")
        assert_true(web_data[0] in rest_data['map1'])
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            self.tg.applyTemp(self.tg.el['link tn_qos_policies'])
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
