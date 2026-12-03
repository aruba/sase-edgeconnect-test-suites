import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_optimization_map,
    pytest.mark.testTmpGrpOptAddRuleToSecMap
]
class TestTmpGrpOptAddRuleToSecMap(unittest.TestCase):
    """
    Verify priority of rule in second map is start from 1000--Cover bug 29761.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_TmpGrpOptAddRuleToSecMap(self):
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        el = self.tg.be.el['gms_templates_opt_policies']
        
        self.temp = self.tg.el['link tn_opt_policies']
        self.step.genStep("Switch to template '%s'." % self.temp)
        self.tg.switchTemplate(self.temp)
        
        self.step.genStep('Add two rules in default map1 and apply.')
        btn_add_rule = self.tg.be.button(ui_name=el['button add_rule'])
        btn_add_rule.click(0.5)
        btn_add_rule.click(0.5)
        self.tg.be.button(ui_name=self.tg.el['button save'],section=self.tg.be.icon(attr=self.tg.el['icon temp_control_panel'],comment='Template control panel').xpath).click(1)
        self.tg.waitWaitingDialogInvisiable()
        
        self.step.genStep('Add a second map.')
        self.tg.be.button(ui_name=el['button add_map']).click(1)
        name1 = genRandomChar("alphabet", 8)
        self.tg.be.inputbox(ui_name=el['inputbox map_name']).set(name1)
        self.tg.be.button(ui_name=el['button add']).click(1)
        
        self.step.genStep('Add a new rule to this map.')
        self.tg.be.button(ui_name=el['button add_rule']).click(1)
        
        start_pri = self.drive_data['def_start_pri'][0]
        self.step.genStep('Verify priority of the new rule is "%s".' % start_pri)
        assert_equal(start_pri, self.tg.tb.data()[0][0])
        
    def tearDown(self):
        try:
            self.tg.delTempGroup(self.groupname)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
