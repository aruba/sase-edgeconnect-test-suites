import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_add_lower_route_policy_priority
]
class TestFlowReclassificationWorksWithAddLowerRoutePolicy(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27792: Add a lower priority route policy while flow is going through, verify flow get re-classified in 60 seconds
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][2]

    def updateRoutePolicies(self):
        self.step.genInfo('Add a lower route policy priority with priority : %s.' % self.priority2)
        self.spsessions[0].execute("route-map map1 %s match protocol %s any any" % (self.priority2,self.protocol))
        if self.destination1 == 'pass-through':
            self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % self.priority2)
        elif self.destination1 == 'pass-through-unshaped':
            self.spsessions[0].execute("route-map map1 %s set pass-through unshaped" % self.priority2)
        elif self.destination1 == 'drop':
            self.spsessions[0].execute("route-map map1 %s set drop" % self.priority2)

    def verifyFlowsReclassficationWorks(self, flowID, loop=10):
        periodValue=int(self.periodValue)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        interval = periodValue / loop
        flag = False
        self.step.genInfo('interval: %s' % interval)
        self.step.genInfo('priority: %s' % self.priority2)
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

    def test_FlowReclassificationWorksWithAddLowerRoutePolicyPriority(self):
        """
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new Route Policy,set the priority to '10',destination to 'pass-through'.
        3. Generate Traffic :TCP
        4. Check the original tunnel is 'pass-through',priority is '10'.
        5. Add a lower priority route policy : 5
        6. Verify the flow's route policy priority after Flows Reclassification is: '5' in 60 seconds.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


