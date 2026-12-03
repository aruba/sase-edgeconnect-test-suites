import pytest
from api.common.apmgm_dependency import *
import re
import time

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.test_currentflows_filter_max_flows,
    pytest.mark.skip()
]
class TestCurrentFlowsFilterMaxFlows(unittest.TestCase):
    """
    Verify the filter Max Flows works correctly
    author: xjiang 
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.currflows = CurrentFlows()
        self.ports = self.drive_data["ports"]
        self.num_flows = len(self.ports)
        self.tgs_info = createAllTgInfos()

    
    def test_CurrentFlowsFilterMaxFlows(self):
        default_maxflows = self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_max_flows'], ignore_hidden=True).value
        self.step.genStep("Check if flows table is empty")
        #have to sleep more than 30s due to the icmp or udp timing issue
        assert_true(self.currflows.verifyCurrFlowsCount())

        self.step.genStep("Generate %d flows" % self.num_flows)
        sendTrafficsOnPortsByIperf(self.tgs_info[0], self.tgs_info[1], self.ports)
        self.step.genStep("Verify %d flows are shown" % self.num_flows)
        assert_true(self.currflows.verifyCurrFlowsCount(expected = self.num_flows))

        test_maxflows = self.drive_data["test_maxflows"][0]
        self.step.genStep("Set filter Max Flows as %s" % test_maxflows) 

        self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_max_flows'], ignore_hidden=True).set(test_maxflows)
        self.step.genStep("Verify only %s flows shown" % test_maxflows)
        assert_true(self.currflows.verifyCurrFlowsCount(expected = int(test_maxflows)))
        self.step.genStep("Set filter Max Flows back to default value")
        self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_max_flows'], ignore_hidden=True).set(default_maxflows)
        self.step.genStep("Verify %d flows are shown" % self.num_flows)
        assert_true(self.currflows.verifyCurrFlowsCount(expected = self.num_flows))
    
    def tearDown(self):
        try:
            Logout().logout()
            self.step.genStep("Stop the flows")
            abortSendTrafficsByIperf(self.tgs_info[0], self.tgs_info[1])
            clearAllTgInfos(self.tgs_info)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
