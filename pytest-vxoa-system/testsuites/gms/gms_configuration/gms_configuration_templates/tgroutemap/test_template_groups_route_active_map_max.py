import pytest
from api.common.gms_apmgm_dependency import *
import time
import random
import re

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgroutemap,
    pytest.mark.test_template_groups_route_active_map_max,
    pytest.mark.skip()
]
class TestTemplateRouteActiveMax(unittest.TestCase):
    """
    Verify Max entries in Route Policies template to replace active map
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginAp().login())
        self.ap_route = RouteAp()
        self.ap_route.delAllMaps()
        self.ap_route.be.button(ui_name=self.ap_route.ens['button apply']).click()
        self.ap_route.waitWaitingDialogInvisiable()
        self.ap_route.saveChanges()
        self.entries_num = self.ap_route.getRulesNum()
        self.entries_total = self.entries_num["total"]
        self.entries_max = self.entries_num["max"]

        self.ap_window = Sel().getCurrentWindow()
        self.gms_window = Sel().openNewWindow()
        Sel().switchWindow(self.gms_window)
        
        assert_true(LoginGms().login())

        gms_menu = MenuGms()
        self.tg = TemplateGroupsGms()
        gms_menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        self.tree = DynaTreeGms()

        self.sp = ApMgmGlobals.getAppliance()
        self.sp_tree_node = self.sp["mgmt_addr"] + " (" + self.sp["name"].upper() + ")"

        self.groupname = None
        self.timeout = 300

        self.el = self.tg.be.el['gms_templates_route_policies']
        
    def test_templateRouteActiveMax(self):
        self.step.genStep("Calculate rules to be added.")
        Sel().switchWindow(self.ap_window)
        active_map = self.ap_route.be.select(ui_name=self.ap_route.ens['select select_map']).value
        entries = self.ap_route.tb.data()
        count = len(entries)
        for r in entries:
            if r[self.ap_route.cols_index['Priority']] == self.ap_route.ens['section div_table'] or 999 < int(r[self.ap_route.cols_index['Priority']]) < 10000:
                count -= 1
        
        tg = self.tg

        Sel().switchWindow(self.gms_window)

        self.step.genStep("Select appliance")
        self.tree.select(self.sp_tree_node)

        self.step.genStep("Create a new template group and switch to template %s" % tg.el["link tn_route_policies"])
        self.groupname = genRandomChar("alphabet", 8)
        tg.addTempGroup(self.groupname)
        tg.switchTemplate(tg.el["link tn_route_policies"])

        self.step.genStep("Add active Route Map(%s) if it doesn't exist" % active_map)
        if not active_map in tg.getMapList():
            tg.be.button(ui_name = self.el['button add_map']).click(1)
            tg.be.inputbox(ui_name = self.el['inputbox map_name'], section=self.el['section create_route_map']).set(map_name)
            tg.be.button(ui_name = self.el['button add'], section=self.el['section create_route_map']).click(1)
            tg.be.button(ui_name = tg.el['button save']).click(5)
            assert_true(map_name in tg.getMapList())

        self.step.genStep("Switch to the %s" % active_map)
        tg.switchMap(active_map)

        self.step.genStep("Enable 'Active Map'")
        tg.setMapActive()

        self.step.genStep("Add Route policies")
        for i in range(self.entries_max - count):
            tg.be.button(ui_name = tg.be.el['gms_templates']['button add_rule']).click()
        
        self.step.genStep("Save the settings")
        tg.be.button(ui_name = tg.el['button save']).click(5)
        time.sleep(8)

        self.step.genStep("Apply the template %s" % tg.el['link tn_route_policies'] )
        assert_true(re.match(self.drive_data["success_prompt_re"][0],
                             self.tg.applyTemp(temps = tg.el['link tn_route_policies'],
                                               timeout = self.timeout)[self.sp["name"].upper()][tg.el['link tn_route_policies']]))

        self.step.genStep("Add one more Route policy")
        tg.be.button(ui_name = tg.be.el['gms_templates']['button add_rule']).click()
        
        self.step.genStep("Save the settings")
        tg.be.button(ui_name = tg.el['button save']).click(5)
        time.sleep(8)

        self.step.genStep("Apply the template %s" % tg.el['link tn_route_policies'])
        assert_true(re.match(self.drive_data["failed_prompt_re"][0],
                             self.tg.applyTemp(tg.el['link tn_route_policies'])[self.sp["name"].upper()][tg.el['link tn_route_policies']]))

    def tearDown(self):
        try:
            self.step.genStep("Apply the template default map")
            self.tg.switchTempGroup(self.tg.el['default_temp_group'])
            self.tg.applyTemp(self.tg.el['link tn_route_policies'])
            self.step.genStep("Delete the new template groups.")
            self.tg.delTempGroup()
            LogoutGms().logout()
            Sel().switchWindow(self.ap_window)
            LogoutAp().logout()

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
