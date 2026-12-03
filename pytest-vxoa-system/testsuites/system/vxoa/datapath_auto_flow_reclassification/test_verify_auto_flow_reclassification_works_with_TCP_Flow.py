import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.systemtest_vxoa_flowreclassify_min_reg,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_verify_auto_flow_reclassification_works_with_tcp_flow
]
class TestVerifyAutoFlowReclassificationWorksWithTCPFlow(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27038: Verify TCP flow with flow reclassification enabled
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.protocol = self.drive_data['protocol'][0]

    def configRoutePolicies(self, protocol,destination,priority):
        deleteRoutePolicies(self.spsessions[0])
        self.step.genInfo('Add a rule with protocol: %s, destination: %s, priority: %s' % (protocol,destination,priority))
        self.spsessions[0].execute("route-map map1 %s match protocol %s any any" % (priority,protocol))
        self.spsessions[0].execute("route-map map1 %s set pass-through shaped" % priority)

        deleteRoutePolicies(self.spsessions[1])
        self.step.genInfo('Add a rule with protocol: %s, destination: %s, priority: %s' % (protocol,destination,priority))
        self.spsessions[1].execute("route-map map1 %s match protocol %s any any" % (priority,protocol))
        self.spsessions[1].execute("route-map map1 %s set pass-through shaped" % priority)

    def updateRoutePolicies(self):
        self.spsessions[0].execute("route-map map1 %s set drop" % self.priority1)
        self.spsessions[1].execute("route-map map1 %s set drop" % self.priority1)

    def test_VerifyAutoFlowReclassificationWorksWithTCPFlow(self):
        """
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a new Route Policy,set the destination to 'pass-through'.
        3. Generate Traffic :TCP
        4. Check the original tunnel is 'pass-through'.
        5. update the route policy,set the destination to 'drop'.
        6. Verify the tunnel after Flows Reclassfication is 'Policy drop' in 60 seconds.
        """
        self.systemVxoaAutoFlowReclassificationTemp()


