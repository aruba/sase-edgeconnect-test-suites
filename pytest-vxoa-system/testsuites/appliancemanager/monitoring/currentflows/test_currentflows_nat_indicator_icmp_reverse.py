import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.TestCurrentFlowsNATIndicatorICMPReverse,
    pytest.mark.skip()
]
class TestCurrentFlowsNATIndicatorICMPReverse(VxoaNATIndicatorTemp, unittest.TestCase):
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
    
    def test_CurrentFlowsNATIndicatorICMPReverse(self):
        self.vxoaNATIndicatorTemp()
