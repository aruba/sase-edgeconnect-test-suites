import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_add_lower_route_policy_priority_with_acl
]
class TestFlowReclassificationWorksWithAddALowerRoutePolicyPriorityWithACL(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27793: Add a lower priority route policy with ACL while flow is going through, verify flow get re-classified in 60 seconds
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][2]
        self.priority3= self.drive_data['priority'][6]
        self.acl_name = genRandomChar("alphabet", 8)
        self.protocol = self.drive_data['protocol'][0]

    def __deleteAllACLPolicies(self):
        self.step.genInfo('Delete ACL policy on SPA:')
        response = self.spsessions[0].execute("show access-list")
        acl = re.findall(r'ACL (.*) configuration', response)
        list(map(lambda x: self.spsessions[0].execute("no access-list %s" % x), acl))

    def __configACLPolicy(self):
        self.__deleteAllACLPolicies()
        self.step.genStep("Add a ACL %s, set protocol with %s" % (self.acl_name,self.protocol))
        self.spsessions[0].execute('access-list %s %s permit matchstr protocol:%s' % (self.acl_name,self.priority1,self.protocol))
        time.sleep(3)

    def updateRoutePolicies(self):
        self.__configACLPolicy()
        self.step.genInfo('Add a lower route policy priority with priority : %s,ACL : %s' % (self.priority2,self.acl_name))
        self.spsessions[0].execute("route-map map1 %s match acl %s" % (self.priority2,self.acl_name))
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
        interval = periodValue / loop
        flag = False
        self.step.genInfo('interval: %s' % interval)
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            if 'Priority in Map (ACL)' in list(details['Route'].keys()):
                self.step.genInfo('Excepted priority: %s. Actual priority: %s' % (self.priority3, details['Route']['Priority in Map (ACL)']))
                if self.priority3 == details['Route']['Priority in Map (ACL)']:
                    flag = True
                    break
            else:
                self.step.genInfo('Excepted priority: %s. Actual priority: %s' % (self.priority2, details['Route']['Priority in Map']))
                if self.priority2 == details['Route']['Priority in Map']:
                    flag = True
                    break

            self.step.genInfo('waiting for sleep: %ss' % interval)
            time.sleep(interval)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def test_FlowReclassificationWorksWithAddALowerRoutePolicyPriorityWithACL(self):
        """
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new Route Policy,set the priority to '10',destination to 'pass-through'.
        3. Generate Traffic :TCP
        4. Check the original tunnel is 'pass-through',priority is '10'.
        5. Add a ACL
        6. Add a lower priority route policy : 5 with the new added ACL.
        7. Verify the flow's route policy priority after Flows Reclassification is: '5' in 60 seconds.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


    def tearDown_Case(self):
        self.spsessions[0].execute("no route-map map1 %s" % self.priority2)
        self.__deleteAllACLPolicies()