import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.interface_labels,
    pytest.mark.test_InterfaceLabels_verify_route_used
]
class TestInterfaceLabelsverifyrouteused(unittest.TestCase):
    """
    Verify route/Qos/Opt templates used interface labels , it can be deleted
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()   
        self.tg = TemplateGroups()
        self.route_temp = self.tg.el["link tn_route_policies"]
        self.qos_temp = self.tg.el['link tn_qos_policies']
        self.opt_temp = self.tg.el['link tn_opt_policies']
        self.el = self.tg.be.el['gms_templates_route_policies']
        self.qs_el= self.tg.be.el['gms_templates_qos_policies']
        self.opt_el= self.tg.be.el['gms_templates_opt_policies']
        self.tg_el= self.tg.be.el['gms_templates']
        self.lb = InterfaceLabels()
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        
    def test_interfacelabels_verify_route_used(self):
        self.step.genStep("add a new label")
        self.addname = genRandomChar('alphabet', 8)
        self.addname_tb = "Interface %s" % self.addname
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.drive_data['typename'][0])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.addname)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.el['text title']).click(2)

        self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        self.tg.switchTempGroup(self.groupname)
        
        self.tg.switchTemplate(self.route_temp)
        
        self.step.genStep("Add a new rule.")
        self.tg.be.button(ui_name = self.el['button add_rule']).click(1)
        self.tg.tb.set(value={self.el['table match_criteria']: self.addname_tb})
        self.tg.be.button(ui_name = self.tg.el['button save'], section = self.tg.be.icon(attr=self.tg.el['icon temp_control_panel'],comment='Template control panel').loc).click(5)
        
        self.route_data = self.tg.tb.data(columns =[self.el['table match_criteria']])
        assert_true([self.addname_tb] in self.route_data)
        
        self.step.genStep("switch to template -->qos policy page")
        self.tg.switchTemplate(self.qos_temp)
        
        self.step.genStep("Add a new rule.")
        self.tg.be.button(ui_name = self.qs_el['button add_rule']).click(1)
        self.tg.tb.set(value={self.el['table match_criteria']: self.addname_tb})
        self.tg.be.button(ui_name = self.tg.el['button save'], section = self.tg.be.icon(attr=self.tg.el['icon temp_control_panel'],comment='Template control panel').loc).click(5)
        
        self.qos_data = self.tg.tb.data(columns = [self.qs_el['table match_criteria']])
        assert_true([self.addname_tb] in self.qos_data)
        
        self.step.genStep("switch to template -->Optimization policy page")
        self.tg.switchTemplate(self.opt_temp)
        
        self.step.genStep("Add a new rule.")
        self.tg.be.button(ui_name = self.opt_el['button add_rule']).click(1)
        self.tg.tb.set(value={self.el['table match_criteria']: self.addname_tb})
        self.tg.be.button(ui_name = self.tg.el['button save'], section = self.tg.be.icon(attr=self.tg.el['icon temp_control_panel'],comment='Template control panel').loc).click(5)
        
        self.opt_data = self.tg.tb.data(columns = [self.opt_el['table match_criteria']])
        assert_true([self.addname_tb] in self.opt_data)

        self.step.genStep("open the interface labels page and delete the data which we created in first step")
        
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        self.lb.lb_tb.delete(row=self.addname)
        self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.el['text title']).click(2)
        self.lb.be.button(ui_name=self.lb.el['button sub_save'],section=self.lb.be.icon(attr=self.lb.el['icon ui_dialog'],ignore_hidden = True).xpath).click(2)
        
        Sel().refresh()
        
        self.step.genStep("reopen the template group and check the data is not existed under route/qos/opt page")
        
        self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tg.switchTempGroup(self.groupname)
        self.tg.switchTemplate(self.route_temp)
        self.route_ui =self.tg.tb.data(columns =[self.el['table match_criteria']])
        assert_true([self.addname_tb] not in self.route_ui)
        
        self.tg.switchTemplate(self.qos_temp)
        self.qos_ui = self.tg.tb.data(columns = [self.qs_el['table match_criteria']])
        assert_true([self.addname_tb] not in self.qos_ui)
        
        self.tg.switchTemplate(self.opt_temp)
        self.opt_ui = self.tg.tb.data(columns = [self.opt_el['table match_criteria']])
        assert_true([self.addname_tb] not in self.opt_ui)

    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
