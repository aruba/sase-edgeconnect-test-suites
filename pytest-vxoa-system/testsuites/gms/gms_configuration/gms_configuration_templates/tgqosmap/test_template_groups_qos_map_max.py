import pytest
from api.common.gms_apmgm_dependency import *
import time
import random
import re

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgqosmap,
    pytest.mark.TestTemplateQosMapMax,
    pytest.mark.skip()
]
class TestTemplateQosMapMax(unittest.TestCase):
    """
    Verify Max entries in QoS Policies template
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginAp().login())
        self.ap_qos = QoSAp()

        self.ap_qos.delAllMaps()
        self.ap_qos.be.button(ui_name=self.ap_qos.ens['button apply']).click()
        self.ap_qos.waitWaitingDialogInvisiable()
        self.entries_num = self.ap_qos.getRulesNum()
        self.entries_total = self.entries_num["total"]
        self.entries_max = self.entries_num["max"]

        self.ap_window = Sel().getCurrentWindow()
        self.gms_window = Sel().openNewWindow()
        Sel().switchWindow(self.gms_window)
        
        assert_true(LoginGms().login())

        #self.bt_apply_templates = self.drive_data["buttons"][5]
        gms_menu = MenuGms()
        self.tg = TemplateGroupsGms()
        gms_menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        self.tree = DynaTreeGms()
        self.map_name = genRandomChar("alphabet", 8)
        self.map_name_over = genRandomChar("alphabet", 8)

        self.sp = ApMgmGlobals.getAppliance()
        self.sp_tree_node = self.sp["mgmt_addr"] + " (" + self.sp["name"].upper() + ")"

        self.groupname = None
        self.timeout = 300
        
    def test_templateQosMapMax(self):
        self.step.genStep("Calculate rules to be added.")
        Sel().switchWindow(self.ap_window)
        count = self.entries_max - self.entries_total - len(self.drive_data["default_priority_set"])
        
        tg = self.tg
        self.el = tg.be.el['gms_templates_qos_policies']
        map_name = self.map_name
        map_name_over = self.map_name_over

        Sel().switchWindow(self.gms_window)

        self.step.genStep("Select appliance")
        self.tree.select(self.sp_tree_node)

        self.step.genStep("Create a new template group and switch to template %s" % tg.el["link tn_qos_policies"])
        self.groupname = genRandomChar("alphabet", 8)
        tg.addTempGroup(self.groupname)
        tg.switchTemplate(tg.el["link tn_qos_policies"])

        tg.be.button(ui_name = self.el['button add_map']).click(1)
        tg.be.inputbox(ui_name = self.el['inputbox map_name'], section=self.el['section create_qos_map']).set(map_name)
        tg.be.button(ui_name = self.el['button add'], section=self.el['section create_qos_map']).click(1)
        tg.be.button(ui_name = tg.el['button save']).click(5)
        assert_true(map_name in tg.getMapList())


        self.step.genStep("Add QoS policies")
        for i in range(count):
            tg.be.button(ui_name = tg.be.el['gms_templates']['button add_rule']).click()

        self.step.genStep("Save the settings")
        tg.be.button(ui_name = tg.el['button save']).click(5)
        time.sleep(8)

        self.step.genStep("Apply the template %s" % tg.el["link tn_qos_policies"])
        assert_true(re.match(self.drive_data["success_prompt_re"][0],
                             self.tg.applyTemp(temps = tg.el['link tn_qos_policies'],
                                               timeout = self.timeout)[self.sp["name"].upper()][tg.el['link tn_qos_policies']]))

        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group and switch to template %s" % tg.el["link tn_qos_policies"])
        tg.addTempGroup(self.groupname)

        self.step.genStep("Add a Qos Map(%s)." % map_name_over)
        tg.be.button(ui_name = self.el['button add_map']).click(1)
        tg.be.inputbox(ui_name = self.el['inputbox map_name'], section=self.el['section create_qos_map']).set(map_name_over)
        tg.be.button(ui_name = self.el['button add'], section=self.el['section create_qos_map']).click(1)
        tg.be.button(ui_name = tg.el['button save']).click(5)
        assert_true(map_name_over in self.tg.getMapList())

        self.step.genStep("Add one more qos policy")
        tg.be.button(ui_name = tg.el['button add_rule']).click(1)

        self.step.genStep("Verify applying failed")
        assert_true(re.match(self.drive_data["failed_prompt_re"][0],
                             self.tg.applyTemp(tg.el['link tn_qos_policies'])[self.sp["name"].upper()][tg.el['link tn_qos_policies']]))


    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_window)
            self.step.genStep("Delete the new template groups")
            self.tg.delTempGroup()
            LogoutGms().logout()

            self.step.genStep("Delete QoS map on appliance")
            Sel().switchWindow(self.ap_window)
            Sel().refresh()
            time.sleep(2)
            applied_map = self.ap_qos.delAllMaps()
            self.ap_qos.be.button(ui_name=self.ap_qos.ens['button apply']).click()
            self.ap_qos.waitWaitingDialogInvisiable()
            self.ap_qos.saveChanges()
            LogoutAp().logout()

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
