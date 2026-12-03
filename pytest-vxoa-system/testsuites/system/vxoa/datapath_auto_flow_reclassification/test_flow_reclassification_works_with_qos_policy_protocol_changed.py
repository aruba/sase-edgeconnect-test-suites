import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_qos_policy_protocol_changed
]
class TestFlowReclassificationWorksWithQosPolicyProtocolChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28055: Change protocol, verify flow gets re-classified.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        #priority,10,30,5,default
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][3]
        #policy,Route,Opt,QoS
        self.policy=self.drive_data['policy'][2]
        #protocol,tcp,udp,icmp
        self.protocol = self.drive_data['protocol'][2]
        self.protocol2 = self.drive_data['protocol'][1]

    def updateOptPolicy(self):
        self.step.genInfo('Change QoS policy priority protocol to %s' % self.protocol2)
        self.spsessions[0].execute("qos-map map1 %s match matchstr protocol:%s" % (self.priority1,self.protocol2))

    def test_FlowReclassificationWorksWithQosPolicyProtocolChanged(self):
        """
        Preconditions:
        1. Disable 'IP Id auto optimization' for ICMP flow reclassification
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add QoS Policy,set the priority to '10'.
        3. Generate Traffic :ICMP
        4. Check the flow's QoS policy Priority is '10'.
        5. Change OoS policy priority protocol which will deny the ICMP flow.
            qos-map map1 10 match matchstr protocol:tcp
        6. Verify the flow's QoS priority in map after Flows Reclassification is: 'default'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


