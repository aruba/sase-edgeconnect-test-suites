import pytest
from api.common.gms_apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.TestFlowsNATIndicatorUDPReverse_01,
    pytest.mark.skip()
]
class TestFlowsNATIndicatorUDPReverse(GmsFlowsNATIndicatorTemp,unittest.TestCase):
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
        
    def test_FlowsNATIndicatorUDPReverse(self):
        self.gmsFlowsNATIndicatorTemp()
