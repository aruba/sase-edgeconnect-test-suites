import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_route_policy_dscp_changed
]
class TestFlowReclassificationWorksWithRoutePolicyDscpChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27824: Change DSCP value while flow is going through, verify flow get re-classified in 60 seconds.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.destination1 = self.drive_data['destination'][3]
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][2]
        self.dscp_configured1 = self.drive_data['dscp'][0]
        self.dscp_configured2 = self.drive_data['dscp'][1]
        self.restoreInterfaces(self.spsessions,self.sps)
        resetTunnel(self.spsessions, self.sps)
        self.tunnel1 = getTunnelInfo(self.spsessions[0])['name']
        assert_true(self.verifyTunnelUp(tunnel=self.tunnel1))
        self.__configQosPolicy(self.dscp_configured1)
        self.protocol = self.drive_data['protocol'][1]
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))

    def restoreInterfaces(self, spsessions, sps):
        """
        Restore interfaces on both appliances with init config
        spsessions: sessions for both appliances
        sp: nodes info for both appliances
        """
        for i,spsession in enumerate(spsessions):
            cmds = [x for x in sps[i]['init_script'].split('\r\n') if 'system router' in x]
            list(map(lambda x: spsession.execute('no system router rtr%s' % x), list(range(1,5))))
            list(map(lambda x: spsession.execute(x), cmds))
            spsession.execute('write memory')
        time.sleep(60)

    def __configQosPolicy(self, dscp):
        deleteQoSPolicies(self.spsessions[0])
        self.step.genStep("Add QOS policy on SPA and set dscp to %s" % dscp)
        self.spsessions[0].execute('qos-map map1 10 match matchstr any')
        self.spsessions[0].execute('qos-map map1 10 set traffic-class 1 lan-qos %s wan-qos %s' % (dscp, dscp))
        time.sleep(3)

    def updateRoutePolicies(self):
        self.step.genInfo('Add a lower route policy priority with priority : %s,dscp : %s' % (self.priority2,self.dscp_configured1))
        self.spsessions[0].execute("route-map map1 %s match matchstr dscp:%s" % (self.priority2,self.dscp_configured1))
        if self.destination2 == 'pass-through':
            self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % self.priority2)
        elif self.destination2 == 'pass-through-unshaped':
            self.spsessions[0].execute("route-map map1 %s set pass-through unshaped" % self.priority2)
        elif self.destination2 == 'drop':
            self.spsessions[0].execute("route-map map1 %s set drop" % self.priority2)

    def verifyFlowsReclassficationWorks(self, flowID, loop=10):
        periodValue=int(self.periodValue)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            self.step.genInfo('Excepted priority: %s. Actual priority: %s' % (self.priority2, details['Route']['Priority in Map']))
            if self.priority2 == details['Route']['Priority in Map']:
                flag=True
                break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        if self.beyond9600:
            self.step.genInfo("disabling flowID verification as Flow ID will update as per VXOA-83776")
        else:
            assert_equal(flowID,details['Stats']['Flow ID'])

    def after(self):
        self.step.genStep('Update the dscp to: %s which doesn\'t match the flow,Verify priority will be the first one: %s ' % (self.dscp_configured2,self.priority1))
        self.spsessions[0].execute("route-map map1 %s match matchstr dscp:%s" % (self.priority2,self.dscp_configured2))
        loop = 10
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            self.step.genInfo('Excepted priority: %s. Actual priority: %s' % (self.priority1, details['Route']['Priority in Map']))
            if self.priority1 == details['Route']['Priority in Map']:
                flag=True
                break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        if self.beyond9600:
            self.step.genInfo("disabling flowID verification as Flow ID will update as per VXOA-83776")
        else:
            assert_equal(self.flowID,details['Stats']['Flow ID'])

    def test_FlowReclassificationWorksWithRoutePolicyDscpChanged(self):
        """
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add QoS policy on SPA and set dscp to '0'.
        3. Add a new Route Policy,set the priority to '10',destination to 'pass-through'.
        4. Generate Traffic :UDP
        5. Check the original tunnel is 'pass-through',priority is '10'.
        6. Add a lower priority route policy and set the dscp which match the flow(eg.0)
        7. Verify the flow's route policy priority in map after Flows Reclassification is: '5' in 60 seconds
        8. Update the dscp which doesn't match the flow
        9. Verify the flow's route policy priority after Flows Reclassification is the first priority: '10' in 60 seconds
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        deleteQoSPolicies(self.spsessions[0])