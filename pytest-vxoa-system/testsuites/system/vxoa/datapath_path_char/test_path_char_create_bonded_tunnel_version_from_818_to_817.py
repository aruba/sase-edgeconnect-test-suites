import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_path_char_bonded_tunnel_818_to_817,
    pytest.mark.skip()
]
class TestBondedTunnelFROM817TO818(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45915: Downgrade appliances from 8.1.8 to 8.1.7, verify pathchar-state
    author:zdai
    """

    def init(self):
        self.spa_test_version1 = (lab_credentials.get('ip_0353') + '_71799')
        self.spb_test_version1 = (lab_credentials.get('ip_0353') + '_71799')
        self.spa_test_version = '8.1.7'
        self.spb_test_version = '8.1.7'
        self.bonding_policy = 1
        self.overlay_name = "overlay_817_817"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        if (self.spa_test_version1 in self.getCurrentVersion(self.spsessions[0])):
            pass
        else:
            self.step.genStep("Upgrade SPA version to %s" % self.spa_test_version1)
            self.upgradeSP(self.spsessions[0], self.spa_test_version1)

        if (self.spb_test_version1 in self.getCurrentVersion(self.spsessions[1])):
            pass
        else:
            self.step.genStep("Upgrade SPB version to %s" % self.spb_test_version1)
            self.upgradeSP(self.spsessions[1], self.spb_test_version1)
        self.step.genStep("Verify in 8.1.8")
        self.connectGms()
        self.gmsrest.renameInterfaceLabels()
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        self.verifyStateStep()

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        self.step.genStep("Upgrade SPA version to %s" % self.spa_test_version)
        self.upgradeSP(self.spsessions[0], self.spa_test_version)
        self.step.genStep("Upgrade SPB version to %s" % self.spb_test_version)
        self.upgradeSP(self.spsessions[1], self.spb_test_version)
        self.step.genInfo("Verify on 8.1.7")
        self.connectGms()
        self.gmsrest.renameInterfaceLabels()
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()

        self.step.genStep('1.Verify pathchar on 8.1.7 Path state is Default')
        self.sendIperfTraffic()
        self.verifyPathchar(spsession=self.spsessions[0], txstate="Default")
        self.verifyPathchar(spsession=self.spsessions[1], txstate="Default")
        self.step.genStep('2.Verify pathchar after 1min, on 8.1.7 Path state is Short Idle')
        time.sleep(65)
        self.verifyPathchar(spsession=self.spsessions[0], txstate="Short Idle")
        self.verifyPathchar(spsession=self.spsessions[1], txstate="Short Idle")
        self.step.genStep('3.Verify pathchar send traffic again, on 8.1.7 Path state is Default')
        self.sendIperfTraffic()
        time.sleep(5)
        self.verifyPathchar(spsession=self.spsessions[0], txstate="Default")
        self.verifyPathchar(spsession=self.spsessions[1], txstate="Default")
        self.step.genStep('4.Verify pathchar after 6min, on 8.1.7 Path state is Long Idle')
        time.sleep(370)
        self.verifyPathchar(spsession=self.spsessions[0], txstate='Long Idle')
        self.verifyPathchar(spsession=self.spsessions[1], txstate='Long Idle')

    def test_path_char_create_bonded_tunnel_version_from_818_to_817(self):
        self.systemVxoaPathCharTemp()

    def __abortSendTrafficsByIperf(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf3")

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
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
            self.__abortSendTrafficsByIperf()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)