import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_route_policy_interface_changed
]
class TestFlowReclassificationWorksWithRoutePolicyInterfaceChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27968: Change Interface value while flow is going through, verify flow get re-classified in 60 seconds.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][2]
        self.interface1 = 'lan0'
        self.interface2 = 'lan1'
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        if self.tb_para['testbed_type'] == "hardware":
            self.interface1 = 'tlan0'
            self.interface2 = 'tlan1'

    def updateRoutePolicies(self):
        self.step.genInfo('Add a lower route policy priority with priority : %s,interface : %s' % (self.priority2,self.interface1))
        self.spsessions[0].execute("route-map map1 %s match matchstr vlan:%s" % (self.priority2,self.interface1))
        self.spsessions[1].execute("route-map map1 %s match matchstr vlan:%s" % (self.priority2, self.interface1))
        if self.destination2 == 'pass-through':
            self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % self.priority2)
            self.spsessions[1].execute("route-map map1 %s set pass-through shaped" % self.priority2)
        elif self.destination2 == 'pass-through-unshaped':
            self.spsessions[0].execute("route-map map1 %s set pass-through unshaped" % self.priority2)
            self.spsessions[1].execute("route-map map1 %s set pass-through unshaped" % self.priority2)
        elif self.destination2 == 'drop':
            self.spsessions[0].execute("route-map map1 %s set drop" % self.priority2)
            self.spsessions[1].execute("route-map map1 %s set drop" % self.priority2)

    def configRoutePolicies(self, protocol,destination,priority):
        deleteRoutePolicies(self.spsessions[0])
        self.step.genInfo('Add a rule with protocol: %s, destination: %s, priority: %s' % (protocol,destination,priority))
        self.spsessions[0].execute("route-map map1 %s match protocol %s any any" % (priority,protocol))
        self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % priority)
        deleteRoutePolicies(self.spsessions[1])
        self.spsessions[1].execute("route-map map1 %s match protocol %s any any" % (priority,protocol))
        self.spsessions[1].execute("route-map map1 %s set pass-through shaped" % priority)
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

    def after(self):
        self.step.genStep('Update the interface to: %s which doesn\'t match the flow,Verify priority will be the first one: %s ' % (self.interface2,self.priority1))
        self.spsessions[0].execute("route-map map1 %s match matchstr vlan:%s" % (self.priority2,self.interface2))
        loop = 10
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            self.step.genInfo('Excepted priority: %s. Actual priority: %s' %(self.priority1,details['Route']['Priority in Map']))
            if self.priority1 == details['Route']['Priority in Map']:
                flag=True
                break
                flag=False
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        assert_equal(self.flowID,details['Stats']['Flow ID'])

    def test_FlowReclassificationWorksWithRoutePolicyInterfaceChanged(self):
        """
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new Route Policy,set the priority to '10',destination to 'pass-through'.
        3. Generate Traffic :TCP
        4. Check the original tunnel is 'pass-through',priority is '10'.
        5. Add a lower priority route policy and set the interface which match the flow(eg. lan0)
        6. Verify the flow's route policy priority in map after Flows Reclassification is: '5' in 60 seconds
        7. Update the interface which doesn't match the flow
        8. Verify the flow's route policy priority after Flows Reclassification is the first priority: '10' in 60 seconds
        """
        self.systemVxoaAutoFlowReclassificationTemp()
