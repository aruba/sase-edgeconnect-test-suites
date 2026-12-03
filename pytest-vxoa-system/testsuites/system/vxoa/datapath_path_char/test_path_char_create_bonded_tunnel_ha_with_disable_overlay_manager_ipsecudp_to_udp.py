import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_path_char,
    pytest.mark.datapath_path_char_common,
    pytest.mark.test_bonded_ha_disable_ol_manager_ipsecudp_to_udp
]
class TestBondedTunnelDisableOverlayManager(SystemVxoaPathCharTemp, TestCase):
    """
    VXOA-45945: Disable overlay manager and verify pathchar stats,change tunnel settings, and verity pathchar stats no changes
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "disable_ol_man"
        self.ratio_low = 4
        self.ratio_high = 20

    def systemVxoaPathCharTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.step.genStep("Config Overlay Manager Settings tunnel to ipsec-udp")
        self.startOverlayManager(mode="ipsec_udp")
        self.configOverlay()
        self.step.genStep("Then disable overlay manager")
        tmp = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        tmp["enable"] = False
        res = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, tmp)
        self.step.genInfo(res)
        #self.verifyProcess()
        self.step.genStep("Change Overlay Manager Settings tunnel to udp")
        data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        for i, info in enumerate(data["settings"]):
            #self.step.genInfo("mode:" % data["settings"][info]["mode"])
            data["settings"][info]["mode"] = "udp"
        res = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, data)
        self.step.genInfo(res)
        self.verifyStateStep()

    def test_path_char_create_bonded_tunnel_ha_with_disable_overlay_manager_ipsecudp_to_udp(self):
        self.systemVxoaPathCharTemp()

