import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.datapath_accesscontrollists,
    pytest.mark.TestAclPermitDenyFlow
]
class TestAclPermitDenyFlow(FlowsHelpers, TestCase):
    """
    Verify traffic flows match for ACL defined as permitted or denied.
    author: ekundel
    Testlink: vxoa-2935
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.tgs = createAllTgInfos()
        
    def test_AclPermitDenyFlow(self):
        # Create ACL and set "Set Actions-Permit" with value "permit"
        self.step.genStep("ACL Setup. Add ACL rules. Set Permit.")
        self.acl_name = genRandomChar("alphabet", 8)
        self.spsession.execute("access-list %s 10 permit protocol tcp any any any %s" % (self.acl_name, self.drive_data['ports'][0]))
        
        # Create route policy
        # Rule 1: set "Match Criteria-ACL" with the new ACL, "Set Actions-Destination" with tunnel
        # Rule 2: set "Set Actions-Destination" with "[drop]"
        self.step.genStep('Add a new rule and set with the new acl also tunnel.')
        deleteRoutePolicies(self.spsession)
        tunnel_name = getTunnelInfo(self.spsession)['name']
        self.spsession.execute("route-map map1 10 match acl %s" % self.acl_name)
        self.spsession.execute("route-map map1 10 set tunnel %s" % tunnel_name)
        self.step.genStep("Add a new rule and configure Destination with 'pass-through unshaped'.")
        self.spsession.execute("route-map map1 20 match protocol tcp any any any %s" % self.drive_data['ports'][0])
        #change to pass-through in order to make it running on server mode appliance
        self.spsession.execute("route-map map1 20 set pass-through unshaped")
        
        # Send tcp traffic 
        # Verify flow is using the first rule which contains the new ACL
        # Verify flow [Protocol, Status, Outbound Tunnel] is ['tcp', 'OPTIMIZED', 'gms_SEL4-VX1000A_SEL4-VX1000B']
        self.step.genStep('Move to Flows page.')
        assert_true(self.verifyFlowsCount(0, ports=self.drive_data['ports']))
        self.step.genStep("Send traffic.")
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.drive_data['ports'])
        self.step.genStep("Verify the Current Flow table.")
        assert_true(self.verifyFlowsCount(1, ports=self.drive_data['ports']))
        flows_webui = selColumns(self.getFlows(ports=self.drive_data['ports']), [26,27])
        flows_expec = [["tcp", tunnel_name]]
        self.step.genInfo("flows_webui {0} flows_expec {1}".format(flows_webui, flows_expec)) 
        assert_equal(flows_webui, flows_expec)
        self.step.genStep('Stop the traffic.')
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
        
        # Modify the new ACL "Set Actions-Permit" to "deny"
        self.step.genStep('Modify ACL to deny traffic.')
        self.spsession.execute("access-list %s 10 deny protocol ip any any" % self.acl_name)
        
        # Send tcp traffic again
        # Verify the flow is using the second rule
        # Verify flow [Protocol, Outbound Tunnel] is ['tcp', 'Policy drop']
        self.step.genStep('Move to Flows page.')
        assert_true(self.verifyFlowsCount(0, ports=self.drive_data['ports']))
        self.step.genStep("Send traffic again.")
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], self.drive_data['ports'])
        time.sleep(10)
        self.step.genStep("Verify the Current Flow table.")
        assert_true(self.verifyFlowsCount(1, ports=self.drive_data['ports']))
        flows_webui = selColumns(self.getFlows(ports=self.drive_data['ports']), [26,27])
        flows_expec = [["tcp", 'pass-through-unshaped']]
        if flows_expec[0][1] in flows_webui[0][1]:
            flows_webui[0][1] = flows_expec[0][1]
        self.step.genInfo("flows_webui {0} flows_expec {1}".format(flows_webui, flows_expec)) 
        assert_equal(flows_webui, flows_expec)
        
    def tearDown(self):
        try:
            self.step.genStep("Cleanup.")
            abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
            clearAllTgInfos(self.tgs)
            deleteRoutePolicies(self.spsession)
            self.spsession.execute("no access-list %s" % self.acl_name)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()
