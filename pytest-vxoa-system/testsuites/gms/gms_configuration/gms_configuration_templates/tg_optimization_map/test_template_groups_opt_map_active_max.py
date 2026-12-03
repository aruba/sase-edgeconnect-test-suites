import pytest
from api.common.gms_apmgm_dependency import *
import time
import random
import re

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_optimization_map,
    pytest.mark.test_template_groups_opt_map_active_max,
    pytest.mark.skip()
]
class TestTemplateOptActiveMax(unittest.TestCase):
    """
    Verify Max entries in Optimization Policies template to replace active map
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginAp().login())
        self.ap_opt = OptimizationAp()

        self.ap_opt.delAllMaps()
        self.ap_opt.be.button(ui_name = self.ap_opt.ens['button apply']).click()
        self.ap_opt.waitWaitingDialogInvisiable()

        self.entries_num = self.ap_opt.getRulesNum()
        self.entries_total = self.entries_num["total"]
        self.entries_max = self.entries_num["max"]

        self.ap_window = Sel().getCurrentWindow()
        self.gms_window = Sel().openNewWindow()
        Sel().switchWindow(self.gms_window)
        
        assert_true(LoginGms().login())

        gms_menu = MenuGms()
        gms_tabnav = TabNavGms()
        self.tg = TemplateGroupsGms()
        gms_menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        self.tree = DynaTreeGms()

        self.sp = ApMgmGlobals.getAppliance()
        self.sp_tree_node = self.sp["mgmt_addr"] + " (" + self.sp["name"].upper() + ")"

        self.groupname = None
        self.timeout = 300
        
    def test_templateOptActiveMax(self):
        self.step.genStep("Calculate rules to be added.")
        Sel().switchWindow(self.ap_window)
        active_map = self.ap_opt.be.select(ui_name=self.ap_opt.ens['select select_map']).value
        entries = self.ap_opt.tb.data()
        count = len(entries)
        for r in entries:
            if r[self.ap_opt.cols_index['Priority']] == self.ap_opt.ens['section div_table'] or 999 < int(r[self.ap_opt.cols_index['Priority']]) < 10000:
                count -= 1
        
        tg = self.tg
        el = tg.be.el['gms_templates_opt_policies']
        Sel().switchWindow(self.gms_window)

        self.step.genStep("Select appliance")
        self.tree.select(self.sp_tree_node)

        self.step.genStep("Create a new template group and switch to template %s" % tg.el["link tn_opt_policies"])
        self.groupname = genRandomChar("alphabet", 8)
        tg.addTempGroup(self.groupname)
        tg.switchTemplate(tg.el["link tn_opt_policies"])

        self.step.genStep("Add active Optimization Map(%s) if it doesn't exist" % active_map)
        if not active_map in tg.getMapList():
            tg.be.button(ui_name = self.el['button add_map']).click(1)
            tg.be.inputbox(ui_name = self.el['inputbox map_name'], section=self.el['section create_opt_map']).set(map_name)
            tg.be.button(ui_name = self.el['button add'], section=self.el['section create_opt_map']).click(1)
            tg.be.button(ui_name = tg.el['button save']).click(5)
            assert_true(map_name in tg.getMapList())

        self.step.genStep("Switch to the %s" % active_map)
        tg.switchMap(active_map)

        self.step.genStep("Enable 'Active Map'")
        tg.setMapActive()

        self.step.genStep("Add Optimization policies")
        for i in range(self.entries_max - count):
            tg.be.button(ui_name = tg.be.el['gms_templates']['button add_rule']).click()

        self.step.genStep("Save the settings")
        tg.be.button(ui_name = tg.el['button save']).click(5)
        time.sleep(8)

        self.step.genStep("Apply the template %s" % tg.el["link tn_opt_policies"])
        assert_true(re.match(self.drive_data["success_prompt_re"][0],
                             self.tg.applyTemp(temps = tg.el['link tn_opt_policies'], timeout = self.timeout)[self.sp["name"].upper()][tg.el['link tn_opt_policies']]))

        self.step.genStep("Add one more Optimization policy")
        tg.be.button(ui_name = tg.el['button add_rule']).click(1)

        self.step.genStep("Save the settings")
        tg.be.button(ui_name = tg.el['button save']).click(5)
        time.sleep(8)

        self.step.genStep("Verify applying failed")
        assert_true(re.match(self.drive_data["failed_prompt_re"][0],
                             self.tg.applyTemp(tg.el['link tn_opt_policies'])[self.sp["name"].upper()][tg.el['link tn_opt_policies']]))

    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_window)
            self.step.genStep("Apply the template default map")
            self.tg.switchTempGroup(self.tg.el['default_temp_group'])
            self.tg.applyTemp(self.tg.el['link tn_opt_policies'])
            self.step.genStep("Delete the new template groups.")
            self.tg.delTempGroup()
            LogoutGms().logout()
            Sel().switchWindow(self.ap_window)
            LogoutAp().logout()

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
