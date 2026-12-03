import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.TestCurrentFlowsNATIndicatorTCPReverse,
    pytest.mark.skip()
]
class TestCurrentFlowsNATIndicatorTCPReverse(VxoaNATIndicatorTemp, unittest.TestCase):
    """
    Verify NAT indicator is displayed correctly -- tcp flow, reverse
    author: yizhang
    """
    def init(self):
        self.src_sp = ApMgmGlobals.getOtherAppliance()
        self.dst_sp = ApMgmGlobals.getAppliance()
        self.nat = '2'
        self.non_nat = '1'
        
    def generateFlow(self):
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], ['21'], duration=80)
        
    def abortFlow(self):
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
    
    def test_CurrentFlowsNATIndicatorTCPReverse(self):
        self.vxoaNATIndicatorTemp()
