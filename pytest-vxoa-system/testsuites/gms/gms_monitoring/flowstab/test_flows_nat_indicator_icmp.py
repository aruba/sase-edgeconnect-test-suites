import pytest
from api.common.gms_apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.TestFlowsNATIndicatorICMP
]
class TestFlowsNATIndicatorICMP(GmsFlowsNATIndicatorTemp,unittest.TestCase):
    """
    Verify NAT indicator is displayed correctly -- icmp flow
    author: yizhang
    """
        
    def test_FlowsNATIndicatorICMP(self):
        self.gmsFlowsNATIndicatorTemp()
