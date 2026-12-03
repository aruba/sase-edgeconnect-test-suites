import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.TestOverlaysLinkBondingPolicyHighAvailability
]
class TestOverlaysLinkBondingPolicyHighAvailability(SystemVxoaOverlaysLinkBondingPolicy, TestCase):
    """
    vxoa-3190:Verify flow uses High Availability as its Link Bonding Policy correctly.
    
    Failover 0sec
    Use Best Quality Path
    Path Conditioning
    BW Efficiency 50%

    author: yizhang
    """
    def init(self):
        self.bonding_policy = 1
        self.loss = 80
    
    def assertion(self, phase, bw1, bw2):
        delta = 200
        if phase in [1, 3]:
            self.step.genStep("Traffic is load balance.")
            """
            INFO:root:Bandwidth for primary underlay tunnel: 438.17448 Kbps.
            INFO:root:Bandwidth for backup underlay tunnel: 439.10888 Kbps.
            """
            #assert_true(abs(self.max_bw/2 - bw1) < delta)
            #assert_true(abs(self.max_bw/2 - bw2) < delta)
            # Verify traffics are loaded balance between primary and backup underlay tunnels.
            assert_true(abs(bw1 - bw2) < delta)
        else:
            self.step.genStep("Traffic is transmitted via %s." % self.primary2_udl_tunnel)
            """
            INFO:root:Bandwidth for primary underlay tunnel: 0.0 Kbps.
            INFO:root:Bandwidth for backup underlay tunnel: 889.65928 Kbps.
            """
            #assert_true(self.max_bw - bw2 < delta)
            #assert_true(self.max_bw - bw1 - bw2 < delta)
            # Verify traffic is transmitted via backup underlay tunnel.
            assert_true(self.max_bw * 1.05 >= bw2 > bw1)
            
    def test_OverlaysLinkBondingPolicyHighAvailability(self):
        self.systemVxoaOverlaysLinkBondingPolicy()
