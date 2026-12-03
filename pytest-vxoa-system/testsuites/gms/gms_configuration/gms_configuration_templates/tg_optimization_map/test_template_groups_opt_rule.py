import pytest
from api.common.gms_apmgm_dependency import *
from api.common.globals import ApMgmGlobals

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_optimization_map,
    pytest.mark.test_template_groups_opt_rule
]
class TestTemplateGroupsOptRule(unittest.TestCase):
    """
    verify when we apply policies using templates existing rules below 1000 or above 9999 will not be deleted--Optimization Policies.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        
        assert_true(LoginGms().login())
        self.gms_window = Sel().getCurrentWindow()
        self.tg = TemplateGroupsGms()
        menu = MenuGms()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tg_el = self.tg.be.el['gms_templates']
        self.el = self.tg.be.el['gms_templates_opt_policies']
        self.temp = self.tg_el["link tn_opt_policies"]
        self.tg.switchTemplate(self.temp)
        
        self.ap_window = Sel().openNewWindow()
        Sel().switchWindow(self.ap_window)
        self.sps = GmsTestGlobals.getTestbed().SPs()
        assert_true(LoginAp(self.sps[0]).login())
        self.ap_opt = OptimizationAp()
        time.sleep(5)
    def test_TemplateGroupsOptRule(self):
        self.mapname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new Optimization map(%s) in appliance." % self.mapname)
        self.ap_opt.addMap(self.mapname)
        
        self.step.genStep("Add entries in the new Optimization map.")
        priorities = [100,1100,11000]
        for priority in priorities:
            self.ap_opt.be.button(ui_name=self.ap_opt.ens['button add_rule']).click(0.5)
            self.ap_opt.tb.set(value={self.ap_opt.el['table hdr_prio']:priority})
        self.ap_opt.be.button(ui_name=self.ap_opt.ens['button apply']).click(1)
        self.ap_opt.be.wait(10).until(self.ap_opt.be.ec.invisibility_of_element_located(self.ap_opt.be.icon(attr=self.ap_opt.be.el['common_element']['icon wait_dialog'],comment='Waiting Dialog').xpath))
        self.step.genInfo("Route Map entries in appliance: %s" % self.ap_opt.tb.data())
        
        #Add a new rule in GMS
        Sel().switchWindow(self.gms_window)
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        self.tg.switchTempGroup(self.groupname)
        
        self.step.genStep("Switch to template: %s." % self.temp)
        self.tg.switchTemplate(self.temp)
        
        self.step.genStep("Create a Optimization Map(%s)." % self.mapname)
        self.tg.be.button(ui_name = self.el['button add_map']).click(1)
        self.tg.be.inputbox(ui_name = self.el['inputbox map_name']).set(self.mapname)
        self.tg.be.button(ui_name = self.el['button add']).click(2)
        
        self.step.genStep("Add a new rule.")
        self.tg.be.button(ui_name = self.el['button add_rule']).click(1)
        self.ap_opt.tb.set(value={self.el['table priority']:1110})
        self.tg.be.button(ui_name = self.tg_el['button save'], section = self.tg.be.icon(attr=self.tg_el['icon temp_control_panel'],comment='Template control panel').loc).click(2)
        
        test_app = "%s (%s)" % (self.sps[0]["mgmt_addr"],self.sps[0]["name"].upper())
        self.step.genStep("Select an appliance(%s)." % test_app)
        DynaTreeGms().select(test_app)
        
        self.step.genStep("Save and apply the settings of template %s" % self.temp)
        assert_equal(self.drive_data['success_prompt2'][0], self.tg.applyTemp(self.temp)[self.sps[0]["name"].upper()][self.temp])
        
        #Verify the entries is correct in Appliance
        self.step.genStep("Verify the entries in Optimization map in appliance is correct.")
        Sel().switchWindow(self.ap_window)
        Sel().refresh()
        self.ap_opt.be.select(comment='Map list').set(self.mapname)
        table_entries = self.ap_opt.tb.data(columns=self.ap_opt.el['table hdr_prio'])
        priorities[1] = 1110
        
        for priority in priorities:
            self.step.genInfo("Verify '%s' entry is in the optimization table." % priority)
            assert_true([str(priority)] in table_entries)
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.ap_window)
            self.step.genStep("Delete the Optimization map in appliance.")
            self.ap_opt.delMap()
            self.ap_opt.be.button(ui_name=self.ap_opt.ens['button apply']).click(3)
            LogoutAp().logout()
            
            Sel().switchWindow(self.gms_window)
            self.step.genStep("Delete the new template group(%s)." % self.groupname)
            self.tg.delTempGroup()
            LogoutGms().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
