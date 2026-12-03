import pytest
from api.common.gms_apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.TestFlowsNATIndicatorICMPReverse,
    pytest.mark.skip()
]
class TestFlowsNATIndicatorICMPReverse(GmsFlowsNATIndicatorTemp,unittest.TestCase):
    """
    Verify NAT indicator is displayed correctly -- icmp flow, reverse
    author: yizhang
    """
    def init(self):
        self.src_sp = ApMgmGlobals.getOtherAppliance()
        self.dst_sp = ApMgmGlobals.getAppliance()
        self.nat = '2'
        self.non_nat = '1'
    
    def generateFlow(self):
        pinging(self.tgs[1], self.tgs[0])
        time.sleep(15)
        
    def abortFlow(self):
        pingAbort(self.tgs[1])
        
    def test_FlowsNATIndicatorICMPReverse(self):
        self.gmsFlowsNATIndicatorTemp()
