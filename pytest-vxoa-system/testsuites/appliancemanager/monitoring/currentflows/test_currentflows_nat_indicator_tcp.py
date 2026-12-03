import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.TestCurrentFlowsNATIndicatorTCP,
    pytest.mark.skip()
]
class TestCurrentFlowsNATIndicatorTCP(VxoaNATIndicatorTemp, unittest.TestCase):
    """
    Verify NAT indicator is displayed correctly -- tcp flow
    author: yizhang
    """
    def generateFlow(self):
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ['21'])
        
    def abortFlow(self):
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
    
    def test_CurrentFlowsNATIndicatorTCP(self):
        self.vxoaNATIndicatorTemp()
