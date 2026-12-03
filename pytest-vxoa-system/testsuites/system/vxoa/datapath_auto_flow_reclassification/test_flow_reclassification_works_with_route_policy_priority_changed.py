import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_route_policy_priority_changed
]
class TestFlowReclassificationWorksWithRoutePolicyPriorityChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27790: Change route policy priority while flow is going through, verify flow get re-classified in 60 seconds
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][1]

    def updateRoutePolicies(self):
        self.spsessions[0].execute("route-map map1 %s modify-priority %s" % (self.priority1,self.priority2))
        self.spsessions[1].execute("route-map map1 %s modify-priority %s" % (self.priority1, self.priority2))


    def verifyFlowsReclassficationWorks(self, flowID, loop=10):
        periodValue=int(self.periodValue)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        interval = periodValue / loop
        flag = False
        self.step.genInfo('interval: %s' % interval)
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            self.step.genInfo('Excepted priority: %s. Actual priority: %s' %(self.priority2,details['Route']['Priority in Map']))
            if self.priority2 == details['Route']['Priority in Map']:
                flag=True
                break
            self.step.genInfo('waiting for sleep: %ss' % interval)
            time.sleep(interval)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def configRoutePolicies(self, protocol,destination,priority):
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        self.step.genInfo('Add a rule with protocol: %s, destination: %s, priority: %s' % (protocol,destination,priority))
        self.spsessions[0].execute("route-map map1 %s match protocol %s any any" % (priority,protocol))
        self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % priority)
        self.spsessions[1].execute("route-map map1 %s match protocol %s any any" % (priority,protocol))
        self.spsessions[1].execute("route-map map1 %s set pass-through shaped" % priority)


    def test_FlowReclassificationWorksWithRoutePolicyPriorityChanged(self):
        """
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new Route Policy,set the priority to '10',destination to 'pass-through'.
        3. Generate Traffic :TCP
        4. Check the original tunnel is 'pass-through',priority is '10'.
        5. Change route policy priority to '5'.
        6. Verify the flow's route policy priority after Flows Reclassification is: '5' in 60 seconds.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


