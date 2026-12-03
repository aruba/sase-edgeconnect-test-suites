import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_add_lower_qos_policy_priority_with_acl
]
class TestFlowReclassificationWorksWithAddALowerQosPolicyPriorityWithACL(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28054: Add lower priority with ACL, verify flow gets reclassified.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        #priority,10,30,5,default
        self.priority1 = self.drive_data['priority'][3]
        self.priority2= self.drive_data['priority'][0]
        #policy,Route,Opt,QoS
        self.policy=self.drive_data['policy'][2]
        self.acl_name = genRandomChar("alphabet", 8)
        #protocol,tcp,udp,icmp
        self.protocol = self.drive_data['protocol'][2]

    def __deleteAllACLPolicies(self):
        self.step.genInfo('Delete ACL policy on SPA:')
        response = self.spsessions[0].execute("show access-list")
        acl = re.findall(r'ACL (.*) configuration', response)
        list(map(lambda x: self.spsessions[0].execute("no access-list %s" % x), acl))

    def __configACLPolicy(self):
        self.__deleteAllACLPolicies()
        self.step.genStep("Add a ACL %s, set protocol with %s" % (self.acl_name,self.protocol))
        self.spsessions[0].execute('access-list %s %s permit matchstr protocol:%s' % (self.acl_name,self.priority2,self.protocol))
        time.sleep(3)

    def configQoSPolicy(self):
        deleteQoSPolicies(self.spsessions[0])

    def updateQoSPolicy(self):
        self.__configACLPolicy()
        self.step.genInfo('Add a lower qos policy priority with priority : %s,ACL : %s' % (self.priority2,self.acl_name))
        self.spsessions[0].execute("qos-map map1 %s match acl %s" % (self.priority2,self.acl_name))
        self.step.genStep('Set default QoS rule')
        self.spsessions[0].execute('qos-map map1 %s set traffic-class 1 lan-qos trust-lan wan-qos trust-lan' % self.priority2)

    def test_FlowReclassificationWorksWithAddALowerQosPolicyPriorityWithACL(self):
        """
        Preconditions:
        1. Disable 'IP Id auto optimization' for ICMP flow reclassification
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Generate Traffic :ICMP
        3. Check the flow's Qos Priority is 'default'.
        4. Add ACL which will permit the ICMP flow:
           access-list test 10 comment ""
           access-list test 10 permit matchstr protocol:ip
        5. Add a lower Qos Policy '10' to use ACL
        6. Verify the flow's opt priority in map after Flows Reclassification is: '10'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


    def tearDown_Case(self):
        self.spsessions[0].execute("no qos-map map1 %s" % self.priority2)
        self.__deleteAllACLPolicies()