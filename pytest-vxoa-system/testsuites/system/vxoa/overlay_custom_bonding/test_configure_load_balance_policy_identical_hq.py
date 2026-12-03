import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_custom_bonding,
    pytest.mark.overlay_custom_bonding,
    pytest.mark.test_configure_load_balance_policy_identical_hq
]
class TestConfigureLoadBalancePolicyHQ(SystemVxoaOverlayCustomBondingTemp,TestCase):
    """
    VXOA-xxx: Configure Load Balance policy identical to "HQ" per Overlay
    author: Roxanne

    """
    def init(self):
        self.wan_ports = {'primary': [self.wan_labels[self.drive_data['wan_labels'][0]]],
                          'backup': [], 'multiCrossConnect': {}, 'secondary': []}
        self.max_tun = 2

        # Waterfall: Overall Quality
        self.pathLoading = 3
        # Path Conditioning: 2%-20%
        self.minFecPercentage = 2
        self.maxFecPercentage = 20
        # Exclude Links:  On overlay brownout
        self.disqualifyBehavior = 1
        # Link Reorder Frequency: Moderate
        self.linkReorderFrequency = 2
        # Packet Reorder Wait time:  0ms-100ms
        self.minPOCWait = 0
        self.maxPOCWait = 100
        # FEC Wait Time : 2ms
        self.fecWaitTime = 80

    def test_configure_load_balance_policy_identical_hq(self):
        self.systemVxoaOverlayCustomBondingNoTrafficTemp()

    def changeOverlayFromCLI(self):
        self.step.genStep("Change Overlay from CLI")
        self.bonding_policy = 'hq'
        for i in range(2):
            self.spsessions[i].execute("overlay %s bonding-policy %s" % (self.overlay_name, self.expect_bonding_policy[self.bonding_policy]))