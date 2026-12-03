import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bridge,
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_overlays,
    pytest.mark.TestOverlaysLinkBondingPolicyHighQuality
]
class TestOverlaysLinkBondingPolicyHighQuality(SystemVxoaOverlaysLinkBondingPolicy, TestCase):
    """
    vxoa-3191:Verify flow uses High Quality as its Link Bonding Policy correctly.

    Failover <1sec
    Use Best Quality Path
    Path Conditioning
    BW Efficiency >80%

    author: yizhang
    """

    def init(self):
        self.bonding_policy = 2
        self.loss = 40

    def assertion(self, phase, bw1, bw2):
        delta = 200
        efficiency = 0.8
        self.step.genInfo("Max bw:%s, bw1:%s, bw2:%s, delta:%s" % (self.max_bw, bw1, bw2, delta))
        if phase == 1:
            self.spsessions[0].execute("show tunnel")
            self.step.genStep("Traffic is transmitted via %s." % self.primary1_udl_tunnel)
            # assert_true(abs(self.max_bw - bw1) < delta or abs(self.max_bw/2 - bw1) < delta)
            # assert_true(abs(self.max_bw - bw1 - bw2) < delta)
            # Verify traffic is transmitted via bw1(primary 1 underlay tunnel).
            # assert_true(self.max_bw >= bw1 > bw2 or abs(self.max_bw - bw2) <= delta)
            # assert_true((self.max_bw * 1.05) >= bw1 > bw2 or abs(self.max_bw - bw2) <= delta)
            assert_true((self.max_bw * 1.1) >= bw1 > bw2 or abs(self.max_bw - bw2) <= delta)
        elif phase == 2:
            self.spsessions[0].execute("show tunnel")
            self.step.genStep("80 percent Traffic is transmitted via %s. The rest is transmitted via %s." % (
            self.primary2_udl_tunnel, self.primary1_udl_tunnel))
            # Verify that traffic is transmitted via bw2(primary 2 underlay tunnel).
            # assert_true(efficiency * self.max_bw <= bw2 <= self.max_bw)
            # assert_true(efficiency * self.max_bw * 0.9 <= bw2 <= self.max_bw * 1.05)
            assert_true(efficiency * self.max_bw * 0.9 <= bw2 <= self.max_bw * 1.1)
            # And verify the rest traffic is transmitted via bw1(primary 1 underlay tunnel).
            assert_true(bw1 < (1 - efficiency) * self.max_bw)
        else:
            self.spsessions[0].execute("show tunnel")
            self.step.genStep("Traffic is transmitted via %s." % self.primary2_udl_tunnel)
            # assert_true(abs(self.max_bw - bw1 - bw2) < delta)
            # assert_true(abs(self.max_bw - bw2) < delta or abs(self.max_bw/2 - bw2) < delta)
            # Verify traffic is transmitted via bw2(primary 2 underlay tunnel).
            #          assert_true(self.max_bw >= bw2 > bw1 or abs(self.max_bw - bw2) <= delta)
            # assert_true((self.max_bw * 1.05) >= bw2 > bw1 or abs(self.max_bw - bw2) <= delta)
            assert_true((self.max_bw * 1.1) >= bw2 > bw1 or abs(self.max_bw - bw2) <= delta)

    def test_OverlaysLinkBondingPolicyHighQuality(self):
        self.systemVxoaOverlaysLinkBondingPolicy()
