import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.datapath_policies_qosmap,
    pytest.mark.TestQosPoliciesWithDifferentPriority
]
class TestQosPoliciesWithDifferentPriority(FlowsHelpers, TestCase):
    """
    vxoa-2931:Verify Qos policy basic case
    vxoa-2934:Verify Qos map priority
    vxoa-2933:Verify Qos default policy
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.tg_info = createAllTgInfos()
        self.tga = self.tg_info[0]
        self.tgb = self.tg_info[1]
    
    def __verifyFlow(self, pri, tc, lan, wan):
        self.step.genStep('Verify flow table is empty.')
        assert_true(self.verifyFlowsCount(0,ports=self.drive_data['port']))
        self.step.genStep('Send tcp traffic and verify flow is displayed.')
        sendTrafficsOnPortsByIperf(self.tgb, self.tga, self.port)
        assert_true(self.verifyFlowsCount(1,ports=self.drive_data['port']))
        self.step.genStep('Check flow detail, verify the flow is using the rule with priority "%s", Traffic Class is "%s", LAN DSCP is "%s", WAN DSCP is "%s".' % (pri, tc, lan, wan))
        detail = self.getFlowDetailRest(val=self.port[0])['General']['QoS']
        assert_equal(detail['Priority in Map'], pri)

        sp_version = getApplianceVersion(self.spsession, "first_3d_int")
        self.step.genInfo('Get spa version: %s' % sp_version)
        if sp_version > 814 or sp_version == 0:
            assert_equal(detail['Traffic Class Configured'], tc)
        else:
            assert_equal(detail['Traffic Class'], tc)
        assert_equal(detail['LAN DSCP Configured'], lan)
        assert_equal(detail['WAN DSCP Configured'], wan)
        self.step.genStep('Stop traffic.')
        abortSendTrafficsByIperf(self.tgb, self.tga)
        
    def test_QosPoliciesWithDifferentPriority(self):
        self.port = self.drive_data['port']
        pri = self.drive_data['priority']
        tc = self.drive_data['tc']
        dscp = self.drive_data['dscp']
        
        # vxoa-2931:Verify Qos policy basic case
        # Add Rule with priority 10, set action as traffic class 3 - interactive, the rest default.
        # Add another Rule with priority 20, source and destination subnets, set action as traffic class 1 - default, LAN DSCP af11, WAN DSCP af12.
        self.step.genStep('Go to QoS Policies page and clear the table.')
        deleteQoSPolicies(self.spsession)
        self.step.genStep('Add rule with Priority "%s", Traffic Class "%s", the rest default.' % (pri[0], tc[0]))
        self.spsession.execute("qos-map map1 %s match protocol ip any any" % pri[0])
        self.spsession.execute("qos-map map1 %s set traffic-class %s" % (pri[0], tc[0]))
        self.step.genStep('Add another rule with Priority "%s", Traffic Class "%s", LAN QoS "%s", WAN QoS "%s".' % (pri[1], tc[1], dscp[0], dscp[1]))
        self.spsession.execute("qos-map map1 %s match protocol ip any any" % pri[1])
        self.spsession.execute("qos-map map1 %s set traffic-class %s lan-qos %s wan-qos %s" % (pri[1], tc[1], dscp[0], dscp[1]))
        
        # Go to Webui, Monitoring -> Current Flows (detailed).
        # Find the QoS policy priority, verify it is priority 10, and traffic class is 3.
        self.__verifyFlow(pri[0], tc[0], dscp[2], dscp[2])
        
        # vxoa-2934:Verify Qos map priority
        # Change the first rule's prioritiy from 10 to 30.
        self.step.genStep("Change the first rule's prioritiy from '%s' to '%s'." % (pri[0], pri[2]))
        self.spsession.execute("no qos-map map1 %s" % pri[0])
        self.spsession.execute("qos-map map1 %s match protocol ip any any" % pri[2])
        self.spsession.execute("qos-map map1 %s set traffic-class %s" % (pri[2], tc[0]))
        
        # Go to Webui, Monitoring -> Current Flows (detailed).
        # Find the QoS policy priority, verify it is priority 20. 
        # Verify the traffic class is 1, LAN DSCP is af11, and WAN DSCP is af12.
        self.__verifyFlow(pri[1], tc[1], dscp[0], dscp[1])
        
        # vxoa-2933:Verify Qos default policy
        # Delete all QoS policies.
        self.step.genStep('Delete all QoS policies.')
        deleteQoSPolicies(self.spsession)
        
        # Verify it takes the default policy. 
        # Verify LAN QoS  is trust-lan, and WAN QoS is trust-lan.
        self.__verifyFlow(pri[3], tc[1], dscp[2], dscp[2])
        
    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            abortSendTrafficsByIperf(self.tgb, self.tga)
            clearAllTgInfos(self.tg_info)
            deleteQoSPolicies(self.spsession)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()

        
