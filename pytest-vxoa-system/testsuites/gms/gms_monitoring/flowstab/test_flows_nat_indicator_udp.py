import pytest
from api.common.gms_apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.TestFlowsNATIndicatorUDP_01
]

class TestFlowsNATIndicatorUDP(GmsFlowsNATIndicatorTemp,unittest.TestCase):
    """
    Verify NAT indicator is displayed correctly -- udp flow
    author: yizhang
    """
    def generateFlow(self):
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ['43'], 'udp')
        
    def abortFlow(self):
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        
    def test_FlowsNATIndicatorUDP(self):
        self.gmsFlowsNATIndicatorTemp()
