import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_custom_bonding,
    pytest.mark.overlay_custom_bonding,
    pytest.mark.test_configure_one_primary_interface_for_wan_bonding
]
class TestConfigureOnePrimaryInterfaceForWanBonding(SystemVxoaOverlayCustomBondingTemp,TestCase):
    """
    VXOA-xxx: Configure One Primary Interface for WAN bonding, verify overlay from CLI,
    modify primary interface with different labels and verify persistency
    author: Roxanne

    """
    def init(self):
        self.wan_ports = {'primary': [self.wan_labels[self.drive_data['wan_labels'][0]]],
                          'backup': [], 'multiCrossConnect': {}, 'secondary': []}
        self.max_tun = 2
        self.max_tun1 = self.max_tun

    def test_configure_one_primary_interface_for_wan_bonding(self):
        self.systemVxoaOverlayCustomBondingConfigurationTemp()

    def verifyOverlayConfiguration(self):
        self.verifyOverlayConfigurationFromCLI(wan_labels=[self.drive_data['wan_labels'][0]])
        self.verifyOverlayConfigurationFromTunbug()

    def changeOverlayConfiguration(self):
        self.wan_ports = {'primary': [self.wan_labels[self.drive_data['wan_labels'][1]]],
                          'backup': [], 'multiCrossConnect': {}, 'secondary': []}
        self.updateOverlay({'wanPorts': self.wan_ports})
        time.sleep(40)

    def verifyOverlayConfigurationAgain(self):
        self.verifyOverlayConfigurationFromCLI(wan_labels=[self.drive_data['wan_labels'][1]])
        self.verifyOverlayConfigurationFromTunbug()

    def verifyOverlayConfigurationFromCLI(self, wan_labels):
        self.step.genStep("Verify overlay configuration from CLI")
        ret = self.spsessions[0].execute("show overlay")
        actual_bonding_policy = re.findall(r'Bonding policy:\s+(\S+)', ret)[0]
        self.step.genInfo("expected bonding policy: %s, actual bonding policy: %s" % (
        self.expect_bonding_policy[self.bonding_policy], actual_bonding_policy))
        assert_equal(actual_bonding_policy, self.expect_bonding_policy[self.bonding_policy])

        actual_wanlabels = re.findall(r'Wan label:\s+(\S+)', ret)
        self.step.genInfo("expected wan label: %s, actual wan label: %s" % (
            wan_labels, actual_wanlabels))
        assert_equal(actual_wanlabels, wan_labels)

    def verifyOverlayConfigurationFromTunbug(self):
        self.step.genStep("Verify overlay configuration from tunbug")
        ret = self.spsessions[0].execute("tunbug noo")
        actual_bonding_policy = re.findall(r'Bonding policy:\s+(\S+)', ret)[0]
        self.step.genInfo("expected bonding policy: %s, actual bonding policy: %s" % (
            self.expect_bonding_policy_tunbug[self.bonding_policy], actual_bonding_policy))
        assert_equal(actual_bonding_policy, self.expect_bonding_policy_tunbug[self.bonding_policy])

    def configLabels(self):
        self.step.genStep('Configure Interface labels on appliances')
        self.configLabelsOnSP(self.spsessions[0], "wan0", self.wan_labels[self.drive_data['wan_labels'][0]])
        self.configLabelsOnSP(self.spsessions[0], "wan1", self.wan_labels[self.drive_data['wan_labels'][1]])
        self.configLabelsOnSP(self.spsessions[1], "wan0", self.wan_labels[self.drive_data['wan_labels'][0]])
        self.configLabelsOnSP(self.spsessions[1], "wan1", self.wan_labels[self.drive_data['wan_labels'][1]])

    def restore(self):
        self.step.genStep('Restore Interface labels on appliances')
        self.configLabelsOnSP(self.spsessions[0], "wan0", self.wan_labels[self.drive_data['wan_labels'][0]], False)
        self.configLabelsOnSP(self.spsessions[0], "wan1", self.wan_labels[self.drive_data['wan_labels'][1]], False)
        self.configLabelsOnSP(self.spsessions[1], "wan0", self.wan_labels[self.drive_data['wan_labels'][0]], False)
        self.configLabelsOnSP(self.spsessions[1], "wan1", self.wan_labels[self.drive_data['wan_labels'][1]], False)