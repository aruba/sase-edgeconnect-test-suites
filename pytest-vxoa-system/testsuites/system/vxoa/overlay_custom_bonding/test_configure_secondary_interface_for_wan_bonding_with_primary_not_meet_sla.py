import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_custom_bonding,
    pytest.mark.overlay_custom_bonding,
    pytest.mark.test_configure_secondary_interface_for_wan_bonding_with_primary_not_meet_sla
]
class TestConfigureSecondaryInterfaceForWanBondingWithPrimaryNotMeetingSLA(SystemVxoaOverlayCustomBondingTemp,TestCase):
    """
    VXOA-xxx: Configure Secondary Interface for WAN bonding with "primary not meeting SLA" condition,
    verify overlay from CLI, modify secondary interface with different labels and verify persistency
    author: Roxanne

    """
    def init(self):
        self.wan_ports = {'primary': [self.wan_labels[self.drive_data['wan_labels'][1]]], 'backup': [],
                          'multiCrossConnect': {}, 'secondary': [self.wan_labels[self.drive_data['wan_labels'][0]]]}
        self.useSecondaryOnBrownout = True
        self.max_tun = 3
        self.max_tun1 = self.max_tun

    def test_configure_secondary_interface_for_wan_bonding_with_primary_not_meet_sla(self):
        self.systemVxoaOverlayCustomBondingConfigurationTemp()

    def verifyOverlayConfiguration(self):
        self.verifyOverlayConfigurationFromCLI(
            wan_labels=[self.drive_data['wan_labels'][0], self.drive_data['wan_labels'][1]])
        self.verifyOverlayConfigurationFromTunbug()

    def changeOverlayConfiguration(self):
        self.wan_ports = {'primary': [self.wan_labels[self.drive_data['wan_labels'][0]]], 'backup': [],
                          'multiCrossConnect': {}, 'secondary': [self.wan_labels[self.drive_data['wan_labels'][1]]]}
        time.sleep(30)

    def verifyOverlayConfigurationAgain(self):
        self.verifyOverlayConfigurationFromCLI(
            wan_labels=[self.drive_data['wan_labels'][0], self.drive_data['wan_labels'][1]])
        self.verifyOverlayConfigurationFromTunbug()

    def verifyOverlayConfigurationFromCLI(self, wan_labels):
        self.step.genStep("Verify overlay configuration from CLI")
        ret = self.spsessions[0].execute("show overlay")
        '''
        Overlay Name(ID)(Zone):  test(1)(0)
        Brownout Loss:           0.000000
        Brownout latency:        0
        Brownout Jitter:         0
        Bonding policy:          custom
        Load balance policy:             waterfall-by-quality
        Boost :          0
        Minimum Fec percentage :                 2.000000
        Maximum Fec percentage :                 20.000000
        FEC wait time :          80ms
        Min/Max POC wait time :          0ms/100ms
        Reorder speed:           moderate
        Disqualify behavior:             on-overlay-brownout
        Service-level-objective for inet breakout :              auto
        Pathload for inet breakout :             waterfall
        Internet loadbalance brownout Loss:              0.000000
        Internet loadbalance brownout latency:   0
        Internet loadbalance brownout Jitter:    0
        Internet exclude brownout links(fallthrough to next policy):     Disabled
        Wan label: MPLS1
                Priority:       1
                Cost:   0
                Boundary behavior:      on-brownout
        '''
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