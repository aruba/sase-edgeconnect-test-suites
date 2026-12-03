import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.TestCurrentFlowsNATIndicatorICMP,
    pytest.mark.skip()
]
class TestCurrentFlowsNATIndicatorICMP(VxoaNATIndicatorTemp, unittest.TestCase):
    """
    Verify NAT indicator is displayed correctly -- icmp flow
    author: yizhang
    """
    def test_CurrentFlowsNATIndicatorICMP(self):
        self.vxoaNATIndicatorTemp()
