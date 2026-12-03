import pytest
from api.common.gms_apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.TestFlowsNATIndicatorTCP
]
class TestFlowsNATIndicatorTCP(GmsFlowsNATIndicatorTemp,unittest.TestCase):
    """
    Verify NAT indicator is displayed correctly -- tcp flow
    author: yizhang
    """
    def generateFlow(self):
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ['21'])
        
    def abortFlow(self):
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        
    def test_FlowsNATIndicatorTCP(self):
        self.gmsFlowsNATIndicatorTemp()
