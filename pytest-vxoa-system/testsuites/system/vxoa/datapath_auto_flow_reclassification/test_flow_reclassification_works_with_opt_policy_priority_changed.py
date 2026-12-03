import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_opt_policy_priority_changed
]
class TestFlowReclassificationWorksWithOptPolicyPriorityChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27980: Change priority, verify flow gets re-classified
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][2]
        #policy,Route,Opt,QoS
        self.policy=self.drive_data['policy'][1]
        self.protocol = self.drive_data['protocol'][2]

    def updateOptPolicy(self):
        self.step.genInfo('Change Opt policy priority from %s to %s' % (self.priority1,self.priority2))
        self.spsessions[0].execute("opt-map map1 %s modify-priority %s" % (self.priority1,self.priority2))

    def test_FlowReclassificationWorksWithOptPolicyPriorityChanged(self):
        """
        Preconditions:
        1. Disable 'IP Id auto optimization' for ICMP flow reclassification
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add Opt Policy,set the priority to '10'.
        3. Generate Traffic :ICMP
        4. Check the flow's Opt policy Priority is '10'.
        5. Change Opt policy priority to '5'.
        6. Verify the flow's Opt policy priority after Flows Reclassification is: '5' in 60 seconds.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


