import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.datapath_policies_optmap,
    pytest.mark.TestOptPoliciesWithDifferentPriority
]
class TestOptPoliciesWithDifferentPriority(FlowsHelpers, TestCase):
    """
    vxoa-2927:Verify basic opt map
    vxoa-2929:Verify nm disabled with an opt policy
    vxoa-2930:Verify opt map default policy
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.tg_info = createAllTgInfos()
        self.tga = self.tg_info[0]
        self.tgb = self.tg_info[1]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        if self.tb_params['testbed_type'] == "virtual":
            self.enableBoostLicense()
    
    def __verifyFlow(self, pri, nm):
        self.step.genStep('Verify flow table is empty.')
        assert_true(self.verifyFlowsCount(0,ports=self.drive_data['port']))
        self.step.genStep('Send tcp traffic and verify flow is displayed.')
        sendTrafficsOnPortsByIperf(self.tgb, self.tga, self.port)
        assert_true(self.verifyFlowsCount(1,ports=self.drive_data['port']))
        self.step.genStep('Check flow detail, verify the flow is using the rule with priority "%s" and network memory is "%s".' % (pri, nm))
        flow_details = self.getFlowDetailRest(val=self.port[0])

        if "Optimization" in list(flow_details['General'].keys()):
            detail = flow_details['General']['Optimization']
        if "Optimization" in list(flow_details.keys()):
            detail = flow_details['Optimization']['Optimization']
        assert_equal(detail['Priority in Map'], pri)
        assert_equal(detail['Network Memory'].lower(), nm)
        self.step.genStep('Stop traffic.')
        abortSendTrafficsByIperf(self.tgb, self.tga)

    def enableBoostLicense(self):

        self.step.genStep("Enable boost license on Appliance A")
        self.spsession.execute('system eclicense boost bandwidth 500')
        self.spsession.execute('system eclicense boost enable')
        self.spsession.execute('write memory')
        time.sleep(30)


    def test_OptPoliciesWithDifferentPriority(self):
        self.port = self.drive_data['port']
        pri = self.drive_data['priority']
        nm = self.drive_data['network_memory']
        
        # vxoa-2927:Verify basic opt map
        self.step.genStep('Go to Optimization Policies page.')
        deleteOptPolicies(self.spsession)
        self.step.genStep('Add rule with Priority "%s", Network Memory "%s".' % (pri[0], nm[0]))
        self.spsession.execute("opt-map map1 %s match protocol ip any any" % pri[0])
        self.spsession.execute("opt-map map1 %s set network-memory max-reduction" % pri[0])
        self.step.genStep('Add another rule with Priority "%s", Network Memory "%s".' % (pri[1], nm[1]))
        self.spsession.execute("opt-map map1 %s match protocol ip any any" % pri[1])
        self.spsession.execute("opt-map map1 %s set network-memory disable" % pri[1])
        
        self.__verifyFlow(pri[0], nm[0])
        
        # vxoa-2929:Verify nm disabled with an opt policy
        self.step.genStep("Change the first rule's prioritiy from '%s' to '%s'." % (pri[0], pri[2]))
        self.spsession.execute("no opt-map map1 %s" % pri[0])
        self.spsession.execute("opt-map map1 %s match protocol ip any any" % pri[2])
        self.spsession.execute("opt-map map1 %s set network-memory max-reduction" % pri[2])
        
        self.__verifyFlow(pri[1], nm[1])
        
        # vxoa-2930:Verify opt map default policy
        self.step.genStep('Delete all optimization policies.')
        deleteOptPolicies(self.spsession)
        
        self.step.genStep('Verify the flow takes the default policy and verify the flow takes proper network memory value.')
        self.__verifyFlow(pri[3], nm[2])
        
    def tearDown(self):
        try:
            abortSendTrafficsByIperf(self.tgb, self.tga)
            clearAllTgInfos(self.tg_info)
            deleteOptPolicies(self.spsession)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.execute("write memory")
            self.spsession.close()

        
