import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.TestCurrentFlowsNATIndicatorUDP,
    pytest.mark.skip()
]
class TestCurrentFlowsNATIndicatorUDP(VxoaNATIndicatorTemp, unittest.TestCase):
    """
    Verify NAT indicator is displayed correctly -- udp flow
    author: yizhang
    """
    def generateFlow(self):
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ['43'], 'udp')
        
    def abortFlow(self):
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
    
    def test_CurrentFlowsNATIndicatorUDP(self):
        self.vxoaNATIndicatorTemp()
