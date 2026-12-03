import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.test_flows_filter_user_defined_app
]
class TestFlowsFilterUDA(unittest.TestCase):
    """
    Verify the filter of User Defined Apps works correctly
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tgs_info = createAllTgInfos()
        tree = DynaTree()
        self.appliance = tree.getAppIPName()
        tree.select("%s (%s)" % (self.appliance[0][0],self.appliance[0][1]))
        self.menu = Menu()
        
    def test_FlowsFilterUDA(self):
        self.step.genStep("Open Templates tab")
        self.tg = TemplateGroups()
        tguda = self.tg.be.el["gms_templates_uda"]
        self.menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        self.step.genStep("Add a new user defined app")
        self.tg.addTempGroup(genRandomChar("alphabet", 8))
        self.tg.switchTemplate(self.tg.el["link tn_uda"])
        self.tg.be.button(ui_name=tguda["button add_rule"]).click()
        appname = genRandomChar("alphabet", 8)
        self.tg.tb.set(value=[None, appname, "tcp", None, None, "21"])
        self.step.genStep("Apply the new user defined app")
        apply_msg = self.tg.applyTemp([self.tg.el["link tn_uda"]])
        assert_equal(apply_msg[self.appliance[0][1]][self.tg.el["link tn_uda"]], tguda["text apply_msg"])
        self.step.genStep("Open Flows tab")
        flows = FlowsTab()
        self.menu.open(flows.menu_nav[0], flows.menu_nav[1])
        self.step.genStep("Generate a flow")
        sendTrafficsOnPortsByIperf(self.tgs_info[0], self.tgs_info[1], ["21", "23"])
        self.step.genStep("Verify user defined app is in application list")
        app_list = flows.be.select(ui_name=flows.el['select def_application']).options
        assert_true(appname in app_list)
        self.step.genStep("Select user defined app and verify flows table")
        flows.be.select(ui_name=flows.el["select def_application"]).set(appname)
        assert_true(flows.verifyCurrFlowsCount(expected=1))
        flow_table1 = flows.data(columns=[flows.el['table application']])
        assert_equal(flow_table1[0][0], appname)
        self.step.genStep("Select other app and verify flows table")
        flows.be.select(ui_name=flows.el["select def_application"]).set("telnet")
        assert_true(flows.verifyCurrFlowsCount(expected=1))
        flow_table2 = flows.data(columns=[flows.el['table application']])
        assert_equal(flow_table2[0][0], 'telnet')
        self.step.genStep("Select all application and verify flows table")
        flows.be.select(ui_name=flows.el["select def_application"]).set("All")
        assert_true(flows.verifyCurrFlowsCount(expected=2))
        flow_table3 = flows.data(columns=[flows.el['table application']])
        assert_true([x for x in flow_table3 if appname in x])
        assert_true([x for x in flow_table3 if "telnet" in x])
        
    def tearDown(self):
        try:
            abortSendTrafficsByIperf(self.tgs_info[0], self.tgs_info[1])
            clearAllTgInfos(self.tgs_info)
            restoreFlowsFilters()
            self.step.genStep("Remove user defined apps")
            self.menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
            self.tg.switchTempGroup(self.tg.el["default_temp_group"])
            self.tg.applyTemp([self.tg.el["link tn_uda"]])
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

