import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.TestCurrentFlowsNATIndicatorUDPReverse,
    pytest.mark.skip()
]
class TestCurrentFlowsNATIndicatorUDPReverse(VxoaNATIndicatorTemp, unittest.TestCase):
    """
    Verify NAT indicator is displayed correctly -- udp flow, reverse
    author: yizhang
    """
    def init(self):
        self.src_sp = ApMgmGlobals.getOtherAppliance()
        self.dst_sp = ApMgmGlobals.getAppliance()
        self.nat = '2'
        self.non_nat = '1'
    
    def generateFlow(self):
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], ['43'], 'udp')
        
    def abortFlow(self):
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
    
    def test_CurrentFlowsNATIndicatorUDPReverse(self):
        self.vxoaNATIndicatorTemp()
