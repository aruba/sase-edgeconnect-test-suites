import pytest
from api.common.gms_dependency import *
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.test_flows_select_appliance
]

class TestFlowsSelectAppliance(unittest.TestCase):
    """
    Verify flow data is displayed when selecting/deselecting appliances
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_FlowsSelectAppliance(self):
        flows = FlowsTab()
        menu = Menu()
        menu.open(flows.menu_nav[0],flows.menu_nav[1])
        tabnav = TabNav()
        tabnav.switch(flows.el['text tab_name'])
        self.tgs_info = createAllTgInfos()
        sendTrafficsOnPortsByIperf(self.tgs_info[0], self.tgs_info[1], ["21"])
        tree = DynaTree()
        apps = tree.getAppIPName()
        expect_result = []
        
        self.step.genStep("Enable host name in customize dialog.")
        flows.setCustomize({flows.el['checkbox customize_hostname']:True})
        
        self.step.genStep("Verify Flows data by selecting appliance one by one ")
        for app_ip,app_name in apps:
            app = "%s (%s)" % (app_ip,app_name)
            self.step.genStep("Select appliance %s in the tree" % app)
            tree.select(app)
            flows.waitProgressBarInvisiable()
            expect_result.append([app_name])
            report_verify = flows.data(columns=[flows.el['checkbox customize_hostname']])
            self.step.genStep("Expected result: %s. Actual result: %s" % (expect_result, report_verify))
            assert_true(assertRecordsEqual(expect_result, report_verify))
            
        self.step.genStep("Verify Flows data by deselecting appliance one by one ")
        all_result = copy.deepcopy(expect_result)
        for app_ip,app_name in apps:
            app = "%s (%s)" % (app_ip,app_name)
            self.step.genStep("Deselect appliance %s in the tree" % app)
            tree.disselect(app)
            flows.waitProgressBarInvisiable()
            expect_result.remove([app_name])
            report_verify = flows.data(columns=[flows.el['checkbox customize_hostname']])
            if expect_result:
                self.step.genStep("Expected result: %s. Actual result: %s" % (expect_result, report_verify))
                assert_true(assertRecordsEqual(expect_result, report_verify))
            else:
                self.step.genStep("Expected result: %s. Actual result: %s" % (all_result, report_verify))
                assert_true(assertRecordsEqual(all_result, report_verify))

    def tearDown(self):
        try:
            abortSendTrafficsByIperf(self.tgs_info[0], self.tgs_info[1])
            clearAllTgInfos(self.tgs_info)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
