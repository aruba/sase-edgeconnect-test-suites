import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_qos_dscp_changed
]
class TestFlowReclassificationWorksWithQosPolicyDscpChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28142: Change DSCP, verify flow gets re-classified.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][3]
        #policy,Route,Opt,QoS
        self.policy=self.drive_data['policy'][2]
        self.protocol = self.drive_data['protocol'][2]
        self.dscp = self.drive_data['dscp'][2]

    def updateQoSPolicy(self):
        self.step.genInfo('Change QoS policy DSCP to %s' % self.dscp)
        self.spsessions[0].execute("qos-map map1 %s match matchstr dscp:%s" % (self.priority1,self.dscp))

    def test_FlowReclassificationWorksWithQosPolicyDscpChanged(self):
        """
        Preconditions:
        1. Disable 'IP Id auto optimization' for ICMP flow reclassification
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add Qos Policy,set the priority to '10'.
        3. Generate Traffic :ICMP
        4. Check the flow's QoS policy Priority is '10'.
        5. Change QoS policy priority dscp which will deny the ICMP flow.
        6. Verify the flow's opt priority in map after Flows Reclassification is: 'default'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


