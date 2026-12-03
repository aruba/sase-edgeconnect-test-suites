import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_route_policy_changed_multiple_times
]
class TestFlowReclassificationWorksWithRoutePolicyChangedMultipleTimes(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27977: Change route policy multiple times when flow is active, verify auto flow-reclassification works.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][2]
        self.destination1 = self.drive_data['destination'][0]
        self.destination2 = self.drive_data['destination'][1]
        self.tunnel2 = self.drive_data['tunnel'][1]
        self.update = 1

        self.step.genStep("delete tunnels")
        self.sps_name = ['A', 'B']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        deleteTunnel(self.spsessions)



    def updateRoutePolicies(self):
        if self.update == 1:
            self.step.genInfo('Update the route policy destination from %s to %s' % (self.destination1, self.destination2))
            self.spsessions[0].execute("route-map map1 %s set pass-through unshaped" % self.priority1)
        if self.update == 2:
            self.step.genInfo('Update the route policy priority with priority : %s,destination : %s' % (self.priority1, self.destination1))
            self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % self.priority1)
        if self.update == 3:
            self.step.genInfo('Update the route policy priority from priority : %s to priority %s' % (self.priority1,self.priority2))
            self.spsessions[0].execute("route-map map1 %s modify-priority %s" % (self.priority1,self.priority2))
        if self.update == 4:
            self.step.genInfo('Update the route policy priority from priority : %s to priority %s' % (self.priority2, self.priority1))
            self.spsessions[0].execute("route-map map1 %s modify-priority %s" % (self.priority2, self.priority1))

    def verifyFlowsReclassficationWorks(self, flowID, loop=15):
        periodValue=int(self.periodValue)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        time.sleep(60)
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val=self.port[0])['General']
            if self.update == 1:
                self.step.genInfo('Excepted tunnel: %s. Actual tunnel: %s' % (self.tunnel2, details['Route']['Tx Action']))
                if self.tunnel2== details['Route']['Tx Action']:
                    flag=True
                    break
            elif self.update == 2:
                self.step.genInfo('Excepted tunnel: %s. Actual tunnel: %s' % (self.tunnel1, details['Route']['Tx Action']))
                if self.tunnel1== details['Route']['Tx Action']:
                    flag=True
                    break
            elif self.update == 3:
                self.step.genInfo('Excepted priority: %s. Actual priority: %s' % (self.priority2, details['Route']['Priority in Map']))
                if self.priority2== details['Route']['Priority in Map']:
                    flag=True
                    break
            elif self.update == 4:
                self.step.genInfo('Excepted priority: %s. Actual priority: %s' % (self.priority1, details['Route']['Priority in Map']))
                if self.priority1== details['Route']['Priority in Map']:
                    flag=True
                    break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def after(self):
        self.update=3
        self.updateRoutePolicies()
        self.verifyFlowsReclassficationWorks(self.flowID)
        self.update=4
        self.updateRoutePolicies()
        self.verifyFlowsReclassficationWorks(self.flowID)

    def test_FlowReclassificationWorksWithRoutePolicyChangedMultipleTimes(self):
        """
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new Route Policy,set the priority to '10',destination to 'pass-through'.
        3. Generate Traffic :TCP
        4. Check the original tunnel is 'pass-through',priority is '10'.
        5. Change route policy multiple times:
            a.route-map map1 10 set pass-through-unshaped
            b.route-map map1 10 set pass-through shaped
            c.route-map map1 10 modify-priority 5
            d.route-map map1 5 modify-priority 10
        6. Verify the results:
            a.Verify the flow's tunnel after Flows Reclassification is: 'pass-through-unshaped'
            b.Verify the flow's tunnel after Flows Reclassification is: 'pass-through-shaped'
            c.Verify the flow's priority in map after Flows Reclassification is: '5'
            d.Verify the flow's priority in map after Flows Reclassification is: '10'
        """
        self.systemVxoaAutoFlowReclassificationTemp()

