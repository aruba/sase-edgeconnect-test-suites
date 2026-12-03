import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_overlay,
    pytest.mark.overlays_sd_wan,
    pytest.mark.TestOverlaysSDWANTest14
]
class TestOverlaysSDWANTest14(SystemVxoaOverlaysSDWANHighAvailabilityBondingPolicyLoss, FlowsHelpers, TestCase):
    """
    vxoa-4194:SDWAN HA Bonding Policy Torture Test 14
    author: ytan
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def init(self):
        self.tgs = createSpecificTgInfos(["tga1", "tgb1"])  # This name is from Components section
        self.wanemsessions = [createWanemCliSession(0), createWanemCliSession(1)]

        #self.loss[0] is for wanem0, self.loss[1] is for wanem1,
        #self.loss[0][0] is for wanem0 eth1, self.loss[0][1] is for wanem0 eth2,
        #self.loss[1][0] is for wanem1 eth1, self.loss[1][1] is for wanem1 eth2,
        self.expect_lost_ratio = 1.0
        self.max_bw = 50000
        self.iperf_bw = 20000
        self.duration = 3  # 1 minutes

        #loss_str = "%d %d 0 1"%(self.iperf_bw,self.iperf_bw)
        loss_str = "0 0 0 4"
        self.loss = [[loss_str, loss_str],
                     [loss_str, loss_str]
                     ]

    def test_OverlaysSDWANTest14(self):
        self.systemVxoaOverlaysSDWANHighAvailabilityBondingPolicyLoss()


