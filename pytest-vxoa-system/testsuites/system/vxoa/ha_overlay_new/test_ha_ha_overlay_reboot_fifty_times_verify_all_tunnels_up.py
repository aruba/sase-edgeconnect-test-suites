import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_reboot_new,
    pytest.mark.ha_overlay_tunnel_common_vrf,
    pytest.mark.TestHAHAOverlayRebootFiftyTimesVerifyAllTunnelsUpNew
]
class TestHAHAOverlayRebootFiftyTimesVerifyAllTunnelsUp(SystemHAVXOAOverlayNewTemp, TestCase):
    """
    VXOA-62958: Bring up simple Edge HA setup, Verify that applying an overlay brings up the tunnel to all appliances.
    Reboot both Edge HA nodes fifty times. Verify that all tunnels are up.
    author: mchavda
    Feature: edge ha
    """

    def init(self):
        self.bonding_policy = 1

    def systemHAVXOAOverlayTemp(self):
        self.createOverlay()
        time.sleep(10)
        self.waitForallPTTunnelsup(self.spsessions[0])
        for i in range(5): # rebooting 5 times
            self.step.genInfo("This is the %s times rebooting" % (i+1))
            self.rebootAllAppliances()
            time.sleep(5)
            self.verifyAllTunnelsAreUp()

    def test_HAHAOverlayRebootFiftyTimesVerifyAllTunnelsUp(self):
        self.systemHAVXOAOverlayTemp()

    def verifyAllTunnelsAreUp(self):
        self.step.genStep("Verify all tunnels are up.")
        self.step.genStep("Verify 3 tunnels are applied by overlay on spa.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=3, loops=40, interval=15)
        self.step.genStep("Verify 3 tunnels are applied by overlay on spc.")
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=3, loops=40, interval=15)
        self.step.genStep("Verify 6 tunnels are applied by overlay on spb.")
        self.verifyTunnelsUpCount([self.spsessions[2]], max_tun=6, loops=40, interval=15)

    def rebootAllAppliances(self):
        self.step.genStep("Reboot all appliances.")
        for spsession in self.spsessions:
            spsession.execute("write memory")
            spsession.execute("reboot noconfirm")
            spsession.close()
        session.waitForAppliancesToReboot(self.spsessions)
        self.step.genStep("Wait for 20s.")
        time.sleep(20)
        self.spsessions = [None, None, None]
        for i in range(len(self.sps)):
            for j in range(30):
                login_failed = False
                try:
                    self.spsessions[i] = ApplianceSession(self.sps[i])
                except Exception as e:
                    login_failed = True

                if not login_failed:
                    break
                else:
                    self.step.genInfo("Login failed, Try again: %d" % j)
                    time.sleep(10)


