import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_custom_bonding_edgeha,
    pytest.mark.overlay_custom_bonding_edgeha,
    pytest.mark.test_aa_custom_bonding_edgeha_setup
]
class TestAaCustomBondingEdgehaSetup(SystemVxoaOverlayCustomBondingEdgehaTemp,TestCase):
    """
    VXOA-63551: Configure the testbed for the Edge-HA and Enable subnet sharing
    TE-947,
    1. Configure the testbed for the Edge HA configuration
    2. Confiugre the basic subnet sharing enabled on the appliances
    Features covered: EdgeHA , Subnet sharing
    author: bharath.g-m

    """
    def init(self):
        self.wan_ports = {'primary': [self.wan_labels[self.drive_data['wan_labels'][0]]],
                          'backup': [], 'multiCrossConnect': {}, 'secondary': []}
        self.max_tun = 2

        # Waterfall: Overall Quality
        self.pathLoading = 3
        # Path Conditioning: 100%-100% ui ha
        # Now the FEC ratio of single-link HA will be fixed 20%(1:5).
        self.minFecPercentage = 100
        self.maxFecPercentage = 100
        # Exclude Links:  On overlay brownout
        self.disqualifyBehavior = 1
        # Link Reorder Frequency: Moderate
        self.linkReorderFrequency = 2
        # Packet Reorder Wait time:  0ms-100ms
        self.minPOCWait = 0
        self.maxPOCWait = 100
        # FEC Wait Time : 2ms
        self.fecWaitTime = 2

    def test_aa_custom_bonding_edgeha_setup(self):
        self.systemVxoaOverlayCustomBondingEdgehaSetup()

    def changeOverlayFromCLI(self):
        self.step.genStep("Change Overlay from CLI")
        self.bonding_policy = 'ha'
        for i in range(2):
            self.spsessions[i].execute("overlay %s bonding-policy %s" % (self.overlay_name, self.expect_bonding_policy[self.bonding_policy]))