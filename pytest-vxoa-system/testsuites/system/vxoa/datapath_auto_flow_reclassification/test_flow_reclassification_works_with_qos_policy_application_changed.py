import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_qos_policy_application_changed
]
class TestFlowReclassificationWorksWithQosPolicyApplicationChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28141: Change Application, verify flow gets re-classified.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][3]
        #policy,Route,Opt,QoS
        self.policy=self.drive_data['policy'][2]
        self.protocol = self.drive_data['protocol'][2]
        self.application = 'aol'

    def updateQoSPolicy(self):
        self.step.genInfo('Change QoS policy application to %s' % self.application)
        self.spsessions[0].execute("qos-map map1 %s match matchstr application:%s" % (self.priority1,self.application))

    def test_FlowReclassificationWorksWithQosPolicyApplicationChanged(self):
        """
        Preconditions:
        1. Disable 'IP Id auto optimization' for ICMP flow reclassification
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add QoS Policy,set the priority to '10'.
        3. Generate Traffic :ICMP
        4. Check the flow's QoS policy Priority is '10'.
        5. Change QoS policy priority application which will deny the ICMP flow.
        6. Verify the flow's opt priority in map after Flows Reclassification is: 'default'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


