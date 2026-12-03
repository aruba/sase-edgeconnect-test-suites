import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.test_currentflows_filter_application,
    pytest.mark.skip()
]
class TestCurrentFlowsFilterApplication(unittest.TestCase):
    """
    Verify the filter Application correctly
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
    
    def test_CurrentFlowsFilterApplication(self):
        self.step.genStep("Check if flows table is empty")
        #have to sleep more than 30s due to the icmp or udp timing issue
        assert_true(self.currflows.verifyCurrFlowsCount())

        self.step.genStep("Generate %d flows" % self.num_flows)
        sendTrafficsOnPortsByIperf(self.tgs_info[0], self.tgs_info[1], self.ports)

        self.step.genStep("Verify %d flows are shown" % self.num_flows)
        assert_true(self.currflows.verifyCurrFlowsCount(expected = self.num_flows))

        self.step.genStep("Get statistics of applications")
        appcol = self.currflows.data(columns=[self.currflows.el['table def_application'], self.currflows.el['table def_ip1'], self.currflows.el['table def_ip2']])
        apps = {}
        for app in appcol:
            if app[0] in apps:
                apps[app[0]] += 1
            else:
                apps[app[0]] = 1
        self.step.genInfo("count of flows for each application: %s" % apps)

        self.step.genStep("Apply Application filter for each app and verify flow count")
        el_section = self.currflows.be.icon(attr=self.currflows.el['icon el_section']).xpath
        for app in list(apps.keys()):
            self.currflows.be.inputbox(ui_name=self.currflows.el['inputbox def_application'], section=el_section).set(app)
            assert_true(self.currflows.verifyCurrFlowsCount(expected = apps[app]))
            assert_true(assertRecordsEqual([[app]], self.currflows.tb.data(columns=[self.currflows.el['table def_application']])))

    def tearDown(self):
        try:
            self.step.genStep("Stop the flows")
            abortSendTrafficsByIperf(self.tgs_info[0],self.tgs_info[1])
            clearAllTgInfos(self.tgs_info)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
