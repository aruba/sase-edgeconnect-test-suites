import pytest
from api.common.gms_apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.TestFlowsNATIndicatorTCPReverse,
    pytest.mark.skip()
]
class TestFlowsNATIndicatorTCPReverse(GmsFlowsNATIndicatorTemp, unittest.TestCase):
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
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], ['21'])
        
    def abortFlow(self):
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
    
    def test_FlowsNATIndicatorTCPReverse(self):
        self.gmsFlowsNATIndicatorTemp()
