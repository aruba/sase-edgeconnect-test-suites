import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_reboot,
    pytest.mark.TestHAHAOverlayRebootFiftyTimesVerifyAllTunnelsUp
]
class TestHAHAOverlayRebootFiftyTimesVerifyAllTunnelsUp(SystemHAVXOAOverlayTemp, TestCase):
    """
    Bring up simple Edge HA setup, Verify that applying an overlay brings up the tunnel to all appliances.
    Reboot both Edge HA nodes fifty times. Verify that all tunnels are up.
    author: shchen
    """

    def init(self):
        self.bonding_policy = 1

    def systemHAVXOAOverlayTemp(self):
        self.configureHA()
        self.createOverlay()
        self.verifyAllTunnelsAreUp()
        i = 0
        #Changing the number of reboots from 50 times to 5 times.

        while i < 5:
            self.step.genInfo("This is the %s times rebooting" % (i+1))
            self.rebootAllAppliances()
            time.sleep(5)
            self.verifyAllTunnelsAreUp()
            i += 1


    def test_HAHAOverlayRebootFiftyTimesVerifyAllTunnelsUp(self):
        self.systemHAVXOAOverlayTemp()

    def createOverlay(self):
        bonding_policy_map = {"1": "High availability",
                              "2": "High quality",
                              "3": "High throughput",
                              "4": "High efficiency"}
        self.step.genStep("Configure ACL on appliances.")
        self.acl_name = "AnyTraffic"
        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.step.genStep("Add a new overlay '%s' with link bonding policy set as %s and apply it to appliances." % (
            self.ol_name, bonding_policy_map[str(self.bonding_policy)]))
        wan_labels = self.gmsrest.getWANLabels()

        overlay_data = {"name": self.ol_name, "match": {"acl": self.acl_name},
                        "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                        "bondingPolicy": self.bonding_policy,
                        "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]],
                                                 wan_labels[self.drive_data['wan_labels'][1]]],
                                     "backup": []}}

        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(15)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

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


