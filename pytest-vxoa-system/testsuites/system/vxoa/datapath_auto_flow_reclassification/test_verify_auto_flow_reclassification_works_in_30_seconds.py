import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_verify_auto_flow_reclassification_works_in_30_seconds,
    pytest.mark.skip()
]
class TestVerifyAutoFlowReclassificationWorksIn30Seconds(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-27663: Change flow re-classify period to 30 seconds, verify flow re-classification works in 30 sec
    author: yye
    """

    # Overload the 'init' method to initialize variable
    def init(self):
        self.periodValue = self.drive_data['periodValue'][0]

    def before(self):
        self.configFlowReclassificationPeriod(self.periodValue,True)

    def test_VerifyAutoFlowReclassificationWorksIn30Seconds(self):
        """
        1. Enable and set flow re-classify period to 30 seconds on Orchestrator.
        2. Add a new Route Policy,set the destination to 'pass-through'.
        3. Generate Traffic
        4. Check the original tunnel is 'pass-through'.
        5. update the route policy,set the destination to 'drop'.
        6. Verify the tunnel after Flows Reclassification is 'Policy drop' in 30 seconds.
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        self.step.genStep(
            'Set flow re-classify period to default value %s on Orchestrator:' % self.drive_data['defaultPeriod'][0])
        self.configFlowReclassificationPeriod(self.drive_data['defaultPeriod'][0])
        self.configFlowReclassificationPeriod(self.drive_data['defaultPeriod'][0],False)
