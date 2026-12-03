import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.datapath_policies_routemap,
    pytest.mark.TestRoutePoliciesWithDifferentPriority
]
class TestRoutePoliciesWithDifferentPriority(FlowsHelpers, TestCase):
    """
    vxoa-2919:Verify route policy priority
    vxoa-2920:Verify route map in tunnel down action
    vxoa-2921:Verify route map default policy
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tg_info = createAllTgInfos()
        self.tga = self.tg_info[0]
        self.tgb = self.tg_info[1]
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tunnel = getTunnelInfo(self.spsessions[0])['name']
        # compare current appliance version
        self.sp_version = getApplianceVersion(self.spsessions[0], ret='first_4d_int')
        self.beyond817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        self.beyond815 = compareApplianceVersion(self.spsessions[0], '8.1.5')
        self.beyond9520 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0441')))
    
    def __verifyFlow(self, pri, tunnel):
        self.step.genStep('Verify flow table is empty.')
        assert_true(self.verifyFlowsCount(expected=0,ports=self.port))
        self.step.genStep('Send tcp traffic and verify flow is displayed.')
        sendTrafficsOnPortsByIperf(self.tgb, self.tga, self.port)
        assert_true(self.verifyFlowsCount(expected=1,ports=self.port))
        self.step.genStep('Check flow detail, verify the flow is using the rule with priority "%s" and its tunnel is "%s".' % (pri, tunnel))
        detail = self.getFlowDetailRest(val=self.port[0])['General']['Route']
        self.step.genInfo('Act priority: %s, exp priority: %s.' % (detail['Priority in Map'], pri))
        assert_equal(detail['Priority in Map'], pri)
        act_tunnel = self.flows[0][3]
        exp_tunnel = tunnel
        self.__compareTunnel(act_tunnel,exp_tunnel)

        self.step.genStep('Stop traffic.')
        abortSendTrafficsByIperf(self.tgb, self.tga)

    def __compareTunnel(self,act_tunnel, exp_tunnel):
        self.step.genInfo('Act tunnel: %s, exp tunnel: %s.' % (act_tunnel, exp_tunnel))
        if self.beyond817 or self.sp_version == 0:
            if exp_tunnel == 'pass-through-unshaped' and exp_tunnel in act_tunnel:
                act_tunnel = exp_tunnel
            elif exp_tunnel == 'pass-through' and 'pass-through-unshaped' not in act_tunnel and 'through' in act_tunnel:
                act_tunnel = exp_tunnel
        self.step.genInfo('Act tunnel: %s, exp tunnel: %s.' % (act_tunnel, exp_tunnel))
        assert_equal(act_tunnel, exp_tunnel)

    def test_RoutePoliciesWithDifferentPriority(self):
        self.port = self.drive_data['port']
        pri = self.drive_data['priority']
        dest = self.drive_data['destination']
        fb = self.drive_data['fallback']
        tunnels = self.drive_data['tunnels']
        self.spsessions[0].execute("active-flows reset-all")

        # Enable subnet sharing for optimized-flows
        self.step.genStep("Enable subnet sharing for appliances")
        self.spsessions[0].execute("system auto-subnet enable")
        self.spsessions[0].execute("system auto-subnet add-local-lan  enable")
        self.spsessions[0].execute("system auto-subnet add-local-wan  enable")
        self.spsessions[1].execute("system auto-subnet enable")
        self.spsessions[1].execute("system auto-subnet add-local-lan  enable")
        self.spsessions[1].execute("system auto-subnet add-local-wan  enable")

        # vxoa-2919:Verify route policy priority
        self.step.genStep('Go to Route Policies page.')
        deleteRoutePolicies(self.spsessions[0])
        self.step.genStep('Add rule with Priority "%s", Destination "%s", Fallback "%s".' % (pri[0], dest[0], fb[0]))
        self.spsessions[0].execute("route-map map1 %s match protocol ip any any" % pri[0])
        self.spsessions[0].execute("route-map map1 %s set auto-optimize if-down pass-through" % pri[0])
        self.step.genStep('Add another rule with Priority "%s", Destination "%s".' % (pri[1], dest[1]))
        self.spsessions[0].execute("route-map map1 %s match protocol ip any any" % pri[1])
        self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % pri[1])
        
        self.__verifyFlow(pri[0], self.tunnel)
        
        self.step.genStep("Change the first rule's prioritiy from '%s' to '%s'." % (pri[0], pri[2]))
        self.spsessions[0].execute("no route-map map1 %s" % pri[0])
        self.spsessions[0].execute("route-map map1 %s match protocol ip any any" % pri[2])
        self.spsessions[0].execute("route-map map1 %s set auto-optimize if-down pass-through" % pri[2])
        # Modifying for <redacted-ip>+ as per kennedy's comment on VXOA-77055: Enforce Return Path is set as "Priority in Map" for outbound flow
        self.__verifyFlow(pri[1], tunnels[0])

        # vxoa-2920:Verify route map in tunnel down action
        self.step.genStep('Change the priority of the first rule back to "%s".' % pri[0])
        self.spsessions[0].execute("no route-map map1 %s" % pri[2])
        self.spsessions[0].execute("route-map map1 %s match protocol ip any any" % pri[0])
        self.spsessions[0].execute("route-map map1 %s set auto-optimize if-down pass-through" % pri[0])
        
        self.step.genStep('Admin down the tunnel.')
        genAppAlarm(self.spsessions[0], 'add')
        
        self.step.genStep("Verify traffic takes the tunnel down Fallback action.")
        self.__verifyFlow(pri[0], tunnels[0])
        
        self.step.genStep('Change the first rule with Fallback "%s".' % fb[1])
        self.spsessions[0].execute("route-map map1 %s match protocol ip any any" % pri[0])
        self.spsessions[0].execute("route-map map1 %s set auto-optimize if-down pass-through-unshaped" % pri[0])
        
        self.__verifyFlow(pri[0], tunnels[1])
        
        # vxoa-2921:Verify route map default policy
        self.step.genStep('Delete all route policies.')
        deleteRoutePolicies(self.spsessions[0])
        
        self.step.genStep('Verify the flow takes the default policy and verify the flow takes proper tunnel down Fallback action.')
        self.__verifyFlow(pri[3], tunnels[0])
        
    def tearDown(self):
        try:
            genAppAlarm(self.spsessions[0], 'remove')
            abortSendTrafficsByIperf(self.tgb, self.tga)
            deleteRoutePolicies(self.spsessions[0])
            clearAllTgInfos(self.tg_info)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
            time.sleep(15)
        
