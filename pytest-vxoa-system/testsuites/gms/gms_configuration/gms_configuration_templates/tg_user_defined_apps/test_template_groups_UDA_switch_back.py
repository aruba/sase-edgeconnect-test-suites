import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_user_defined_apps,
    pytest.mark.test_template_groups_UDA_switch_back
]
class TestTempGroupUDASwitchBack(unittest.TestCase):
    """
    Verify saved values will be preserved after switching from other template to UDA template
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_TestTempGroupUDASwitchBack(self):
        self.tg = tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.step.genStep("Create a new template group.")
        groupname = genRandomChar("alphabet", 8)
        tg.addTempGroup(groupname)
        
        template = tg.el['link tn_uda']
        other_template = tg.el['link tn_system']
        self.step.genStep("Switch to '%s'." % template)
        tg.switchTemplate(template)
        
        self.step.genStep("Change settings")
        tg.be.button(ui_name=tg.be.el['gms_templates_uda']['button add_rule']).click(1)
        el = tg.be.el['gms_templates_uda']
        tg.tb.set(value={el['table priority']:random.randint(1000, 50000)/10*10, el['table application']:genRandomChar('alphabet', 8), 
                         el['table protocol']:'tcp', el['table source_ip']:"%s.%s.0.0/16" % (random.randint(1,126), random.randint(1,255)),
                         el['table dest_ip']:"%s.0.0.0/8" % random.randint(1,126), el['table dscp']:None})
        tg.tb.set(value={el['table port']:random.randint(0,65535)})
        old_table = tg.tb.data()
        
        self.step.genStep("Click on 'Save' button.")
        tg.be.button(ui_name=tg.el['button save']).click(3)
        
        self.step.genStep("Switch to '%s' tempalte, then switch back to '%s' template." % (other_template, template))
        tg.switchTemplate(other_template)
        tg.switchTemplate(template)
        
        self.step.genStep('Verify UDA template should have all the values as it was saved in previous step.')
        new_table = tg.tb.data()
        self.step.genInfo('Old table: %s, new table: %s.' % (old_table, new_table))
        assert_true(assertRecordsEqual(old_table, new_table))
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
