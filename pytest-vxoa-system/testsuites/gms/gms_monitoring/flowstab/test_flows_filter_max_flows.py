import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.test_flows_filter_max_flows
]
class TestFlowsFilterMaxFlows(unittest.TestCase):
    """
    Verify the filter Max Flows works correctly
    author: xjiang 
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        menu = Menu()
        tabnav = TabNav()
        self.currflows = FlowsTab()
        menu.open(self.currflows.menu_nav[0], self.currflows.menu_nav[1])
        tabnav.switch(self.currflows.el['text tab_name'])
        self.tree = DynaTree()

        self.tree.select(self.tree.el['link tree_root'])
        self.ports = self.drive_data["ports"]
        self.num_flows = len(self.ports)
        self.tgs_info = createAllTgInfos()

    
    def test_FlowsFilterMaxFlows(self):
        default_maxflows = self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_max_flows'], ignore_hidden=True).value
        self.step.genStep("Check if flows table is empty")
        #have to sleep more than 30s due to the icmp or udp timing issue
        assert_true(self.currflows.verifyCurrFlowsCount())

        self.step.genStep("Generate %d flows" % self.num_flows)
        sendTrafficsOnPortsByIperf(self.tgs_info[0], self.tgs_info[1], self.ports)
        i = 2
        sel=['self.tree.select(self.tree.el["link tree_root"])', 'self.tree.select(appname[random.randint(0,len(appname)-1)])']
        for selection in sel:
            appname = self.tree.getAppliances()
            eval(selection)
            self.num_flows = len(self.ports) * i
            self.step.genStep("%d appliances were selected. Verify %d flows are shown" % (i, self.num_flows))
            assert_true(self.currflows.verifyCurrFlowsCount(expected = self.num_flows))

            test_maxflows = self.drive_data["test_maxflows"][0]
            self.step.genStep("Set filter Max Flows as %s" % test_maxflows) 

            self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_max_flows'], ignore_hidden=True).set(test_maxflows)
            sec = self.currflows.be.icon(attr=self.currflows.el['icon refresh_btn'],ignore_hidden=True).xpath
            assert_equal(self.currflows.be.icon(attr="ui-button-text", ignore_hidden=True, section = sec).text, self.currflows.el['button apply'])

            expected_flows_no = int(test_maxflows) / i * i
            self.step.genStep("Verify only %s flows shown" % test_maxflows)
            assert_true(self.currflows.verifyCurrFlowsCount(expected = expected_flows_no))

            self.step.genStep("Set filter Max Flows back to default value")
            self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_max_flows'], ignore_hidden=True).set(default_maxflows)

            self.step.genStep("Verify %d flows are shown" % self.num_flows)
            assert_true(self.currflows.verifyCurrFlowsCount(expected = self.num_flows))
            self.tree.disselect(self.tree.el['link tree_root'])
            i -= 1

    
    def tearDown(self):
        try:
            self.step.genStep("Stop the flows")
            abortSendTrafficsByIperf(self.tgs_info[0], self.tgs_info[1])
            clearAllTgInfos(self.tgs_info)
            restoreFlowsFilters()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
