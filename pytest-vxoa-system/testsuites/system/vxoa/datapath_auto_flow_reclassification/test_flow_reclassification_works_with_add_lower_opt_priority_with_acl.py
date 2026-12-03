import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_add_lower_opt_priority_with_acl
]
class TestFlowReclassificationWorksWithAddLowerOptPriorityWithAcl(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27982: Add lower priority with ACL, verify flow gets reclassified
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][3]
        #policy,Route,Opt,QoS
        self.policy=self.drive_data['policy'][1]
        self.acl_name = genRandomChar("alphabet", 8)
        self.protocol = self.drive_data['protocol'][2]

    def __deleteAllACLPolicies(self):
        self.step.genInfo('Delete ACL policy on SPA:')
        response = self.spsessions[0].execute("show access-list")
        acl = re.findall(r'ACL (.*) configuration', response)
        list(map(lambda x: self.spsessions[0].execute("no access-list %s" % x), acl))

    def __configACLPolicy(self):
        self.__deleteAllACLPolicies()
        self.step.genStep("Add a ACL %s, set protocol with %s deny" % (self.acl_name,self.protocol))
        self.spsessions[0].execute('access-list %s 10 deny matchstr application:icmp' % self.acl_name)
        time.sleep(3)

    def updateOptPolicy(self):
        self.__configACLPolicy()
        self.spsessions[0].execute("opt-map map1 %s match acl %s" % (self.priority1,self.acl_name))

    def test_FlowReclassificationWorksWithAddLowerOptPriorityWithAcl(self):
        """
        Preconditions:
        1. Disable 'IP Id auto optimization' for ICMP flow reclassification
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new Opt Policy,set the priority to '10'.
        3. Generate Traffic :ICMP
        4. Check the flow's Optimization Priority is '10'.
        5. Add ACL which will deny the ICMP flow:
           access-list test 10 comment ""
           access-list test 10 deny matchstr application:icmp
        6. Change the Opt Policy to use ACL
        7. Verify the flow's opt priority in map after Flows Reclassification is: 'default'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        self.spsessions[0].execute("no opt-map map1 %s" % self.priority2)
        self.__deleteAllACLPolicies()
