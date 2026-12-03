import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_custom_bonding,
    pytest.mark.overlay_custom_bonding,
    pytest.mark.test_configure_multi_primary_interfaces_for_wan_bonding_with_cross_connect
]
class TestConfigureMultiPrimaryInterfacesForWanBondingWithCrossConnect(SystemVxoaOverlayCustomBondingTemp,TestCase):
    """
    VXOA-xxx: Configure Multiple Primary Interfaces for WAN bonding with Cross Connect, verify overlay from CLI,
    modify different labels and verify persistency
    author: Roxanne

    """
    def init(self):
        self.wan_ports = {'primary': [self.wan_labels[self.drive_data['wan_labels'][0]],
                                      self.wan_labels[self.drive_data['wan_labels'][1]]],
                          'backup': [],
                          'multiCrossConnect': {'Group1': [self.wan_labels[self.drive_data['wan_labels'][0]],
                                                           self.wan_labels[self.drive_data['wan_labels'][1]]]},
                          'secondary': []}
        #self.max_tun = 6       Commentted due to cross connect tunnels can not be setup on this testbed
        self.max_tun = 3
        self.max_tun1 = 2   # wan label set to hub and spoke in interface label setting in orch then 2 tunnels will be created
                            # if wan LTE label set to any then 3 tunnels will be created pls check in interface label page

    def test_configure_multi_primary_interfaces_for_wan_bonding_with_cross_connect(self):
        self.systemVxoaOverlayCustomBondingConfigurationTemp()

    def verifyOverlayConfiguration(self):
        self.verifyOverlayConfigurationFromCLI(
            wan_labels=[self.drive_data['wan_labels'][0], self.drive_data['wan_labels'][1]])
        self.verifyOverlayConfigurationFromTunbug()

    def changeOverlayConfiguration(self):
        self.wan_ports = {'primary': [self.wan_labels[self.drive_data['wan_labels'][1]],
                                      self.wan_labels[self.drive_data['wan_labels'][2]]],
                          'backup': [],
                          'multiCrossConnect': {'Group1': [self.wan_labels[self.drive_data['wan_labels'][1]],
                                                           self.wan_labels[self.drive_data['wan_labels'][2]]]},
                          'secondary': []}
        self.updateOverlay({'wanPorts': self.wan_ports})
        time.sleep(30)

    def verifyOverlayConfigurationAgain(self):
        self.verifyOverlayConfigurationFromCLI(
            wan_labels=[self.drive_data['wan_labels'][1], self.drive_data['wan_labels'][2]])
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

    def changeLabels(self):
        self.step.genStep('Change Interface labels on appliances')
        self.configLabelsOnSP(self.spsessions[0], "wan0", self.wan_labels[self.drive_data['wan_labels'][1]])
        self.configLabelsOnSP(self.spsessions[0], "wan1", self.wan_labels[self.drive_data['wan_labels'][2]])
        self.configLabelsOnSP(self.spsessions[1], "wan0", self.wan_labels[self.drive_data['wan_labels'][1]])
        self.configLabelsOnSP(self.spsessions[1], "wan1", self.wan_labels[self.drive_data['wan_labels'][2]])

    def restore(self):
        self.step.genStep('Restore Interface labels on appliances')
        self.configLabelsOnSP(self.spsessions[0], "wan0", self.wan_labels[self.drive_data['wan_labels'][1]], False)
        self.configLabelsOnSP(self.spsessions[0], "wan1", self.wan_labels[self.drive_data['wan_labels'][2]], False)
        self.configLabelsOnSP(self.spsessions[1], "wan0", self.wan_labels[self.drive_data['wan_labels'][1]], False)
        self.configLabelsOnSP(self.spsessions[1], "wan1", self.wan_labels[self.drive_data['wan_labels'][2]], False)