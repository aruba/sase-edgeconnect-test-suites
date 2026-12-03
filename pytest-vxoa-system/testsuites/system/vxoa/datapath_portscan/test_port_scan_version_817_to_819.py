import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.test_port_scan_version_817_to_819,
    pytest.mark.skip()
]
class TestPortscan817to819(SystemVxoaPortScanTemp, TestCase):
    """
    Appliance upgrade from 8.1.7.x to <redacted-ip>, verify portscan
    author:zdai
    """

    def init(self):
        self.spa_test_version = (lab_credentials.get('ip_0348'))
        self.spb_test_version = (lab_credentials.get('ip_0348'))
        self.spa_test_version1 = (lab_credentials.get('ip_0360'))
        self.spb_test_version1 = (lab_credentials.get('ip_0360'))
        self.bonding_policy = 1
        self.overlay_name = "817to819"
        self.spa_current_version = (lab_credentials.get('ip_0348') + '_75534')
        self.spb_current_version = (lab_credentials.get('ip_0348') + '_75534')

    def systemVxoaPortScanTemp(self):
        self.step.genStep("Upgarde to 8.1.7")
        if (self.spa_test_version in self.getCurrentVersion(self.spsessions[0])):
            self.step.genStep("It's %s already,no need to upgrade." % self.spa_test_version)
        else:
            self.step.genStep("Upgrade SPA version to %s" % self.spa_test_version)
            self.upgradeSP(self.spsessions[0], self.spa_test_version)

        if (self.spb_test_version in self.getCurrentVersion(self.spsessions[1])):
            self.step.genStep("It's %s already,no need to upgrade." % self.spb_test_version)

        else:
            self.step.genStep("Upgrade SPB version to %s" % self.spb_test_version)
            self.upgradeSP(self.spsessions[1], self.spb_test_version)

        self.step.genStep("Verify on 8.1.7")
        self.spsession_shell = ApplianceSession(self.sps[0])
        applianceCliToShell(self.spsession_shell)
        self.connectGms()
        self.gmsrest.renameInterfaceLabels()
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        self.sendNmapTraffic()
        self.verifyQueue()

        self.step.genStep("Upgarde to 8.1.9")
        if (self.spa_test_version1 in self.getCurrentVersion(self.spsessions[0])):
            self.step.genStep("It's %s already,no need to upgrade." % self.spa_test_version1)
        else:
            self.step.genStep("Upgrade SPA version to %s" % self.spa_test_version1)
            self.upgradeSP(self.spsessions[0], self.spa_test_version1)

        if (self.spb_test_version1 in self.getCurrentVersion(self.spsessions[1])):
            self.step.genStep("It's %s already,no need to upgrade." % self.spb_test_version1)
        else:
            self.step.genStep("Upgrade SPB version to %s" % self.spb_test_version1)
            self.upgradeSP(self.spsessions[1], self.spb_test_version1)

        self.step.genStep(("Verify on " + lab_credentials.get('ip_0356')))
        self.spsession_shell = ApplianceSession(self.sps[0])
        applianceCliToShell(self.spsession_shell)
        self.connectGms()
        self.gmsrest.renameInterfaceLabels()
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        self.sendNmapTraffic()
        self.verifyQueue()
        pass

    def verifyQueue(self):
        low_que_exp = ["cpkt_rx_lo_0", "cpkt_rx_lo_1", "cpkt_rx_lo_2", "cpkt_rx_lo_3", "cpkt_rx_lo_4", "cpkt_rx_lo_5",
                       "cpkt_rx_lo_6", "cpkt_rx_lo_7", "cpkt_rx_lo_8", "cpkt_rx_lo_9", "cpkt_rx_lo_10", "cpkt_rx_lo_11",
                       "cpkt_rx_lo_12", "cpkt_rx_lo_13", "cpkt_rx_lo_14", "cpkt_rx_lo_15"]
        low_que_act = self.get_queue(spsession=self.spsessions[0], vericolumn="Name", veriqueue="low")
        for i, info in enumerate(low_que_act):
            assert_equal(info, low_que_exp[i])

    def test_port_scan_version_817_to_819(self):
        self.systemVxoaPortScanTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.step.genInfo("Restore version...")
            self.upgradeSP(self.spsessions[0], self.spa_current_version)
            self.upgradeSP(self.spsessions[1], self.spb_current_version)
            if (self.spa_current_version in self.getCurrentVersion(self.spsessions[0])):
                pass
            else:
                self.step.genStep("Restore again, SPA version to %s" % self.spa_current_version)
                self.upgradeSP(self.spsessions[0], self.spa_current_version)

            if (self.spb_current_version in self.getCurrentVersion(self.spsessions[1])):
                pass
            else:
                self.step.genStep("Restore again, SPB version to %s" % self.spb_current_version)
                self.upgradeSP(self.spsessions[1], self.spb_current_version)
            rmWanemDelay(self.wanemsessions[0])
            rmWanemDelay(self.wanemsessions[1])
            closeWanemCliSession(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[1])
            self.abortSendTraffics()
            clearAllTgInfos(self.tgs_info)
            self.gmsrest.removeApplOverlay()
            self.gmsrest.delOverlays()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)