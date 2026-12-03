import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_overlay,
    pytest.mark.overlays_sd_wan,
    pytest.mark.TestOverlaysSDWANTest8
]
class TestOverlaysSDWANTest8(SystemVxoaOverlaysSDWANHighAvailabilityBondingPolicyTorture, FlowsHelpers, TestCase):
    """
    vxoa-4176:SDWAN HA Bonding Policy Torture Test 8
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
        self.loss = [["1000 1000 0 2", "1000 1000 0 5"],
                     ["1000 1000 0 5", "1000 1000 0 2"]
                    ]
        self.expect_lost_ratio = 0
        self.max_bw = 50000

    def before(self):
        pass

    def test_OverlaysSDWANTest8(self):
        self.systemVxoaOverlaysSDWANHighAvailabilityBondingPolicyTorture()


