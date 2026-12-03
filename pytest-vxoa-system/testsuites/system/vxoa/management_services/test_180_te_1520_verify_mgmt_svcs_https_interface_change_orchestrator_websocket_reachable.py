import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_mgmtsvcs,
    pytest.mark.test_180_te_1520_verify_mgmt_svcs_https_interface_change_orchestrator_websocket_reachable
]
class Test180Te1520VerifyMgmtSvcsHttpsInterfaceChangeOrchestratorWebsocketReachable(SystemVrfMgmtSvcsTemp, TestCase):
    """
    SPATMN-8383:
    CFD: VXOA-86791: TE-1520 - Verify Orchestrator Websocket is reachable when the interface for the Management Service: HTTPS, Cloud Portal, Orchestrator is changed from 'any' to 'mgmt0'
    Feature: management services
    Supported Version: <redacted-ip>

    Steps:
    1. Change the interface for the Management Service: HTTPS, Cloud Portal, Orchestrator to mgmt0
    2. Verify Orchestrator Websocket is reachable after the change
    3. Revert back the interface for the Management Service: HTTPS, Cloud Portal, Orchestrator to any
    4. Verify Orchestrator Websocket is reachable after the change

    author: nikhitha
    """

    def test_180_te_1520_verify_mgmt_svcs_https_interface_change_orchestrator_websocket_reachable(self):
        self.step.genStep("Change the interface for the Management Service: HTTPS, Cloud Portal, Orchestrator to mgmt0")
        self.updateMGMTServices(self.sp1['name'], node = 'mgmt0')
        time.sleep(60)
        self.step.genStep("Verify Orchestrator Websocket is reachable after the change")
        out2 = applianceGetBySp(RestURL.GMS_REACHABILITY, self.sp1)
        self.step.genInfo("Output of Orchestrator Websocket reachability API is: %s" % out2)
        for key in list(out2.keys()):
            self.check_orch_ip = re.search('\d+\.\d+\.\d+\.\d+', key)
            if self.check_orch_ip != None:
                self.orch_ip = self.check_orch_ip.group()
                self.reach = out2[self.orch_ip]["webSocket"]
                assert_equal(self.reach,'Reachable')
                self.step.genInfo(" Orchestrator IP:  %s " % self.orch_ip)
                self.step.genInfo(" Orchestrator Websocket:  %s" % self.reach)
                break
            else:
                assert_true(False, "No valid IP found in the output key: %s" % key)

        self.step.genStep("Verify reachability when reverting back the interface for the Management Service: HTTPS, Cloud Portal, Orchestrator to any")
        self.updateMGMTServices(self.sp1['name'], node="any")
        time.sleep(60)
        self.step.genStep("Verify Orchestrator Websocket is reachable after the change")
        out2 = applianceGetBySp(RestURL.GMS_REACHABILITY, self.sp1)
        self.step.genInfo("Output of Orchestrator Websocket reachability API is: %s" % out2)
        for key in list(out2.keys()):
            self.check_orch_ip = re.search('\d+\.\d+\.\d+\.\d+', key)
            if self.check_orch_ip != None:
                self.orch_ip = self.check_orch_ip.group()
                self.reach = out2[self.orch_ip]["webSocket"]
                assert_equal(self.reach, 'Reachable')
                self.step.genInfo(" Orchestrator IP:  %s " % self.orch_ip)
                self.step.genInfo(" Orchestrator Websocket:  %s" % self.reach)
                break
            else:
                assert_true(False, "No valid IP found in the output key: %s" % key)


    def tearDown(self):
        self.updateMGMTServices(self.sp1['name'], node="any")
        time.sleep(60)
        for sess in self.allspsessions:
            sess.close()


