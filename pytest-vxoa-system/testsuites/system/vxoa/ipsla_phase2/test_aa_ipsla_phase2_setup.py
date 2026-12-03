import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla_phase2,
    pytest.mark.test_aa_ipsla_phase2_setup
]
class TestIpslaPhase2Setup(SystemVxoaIPSLAPhase2Temp, TestCase):
    """
    Setup for ipsla phase-2 testcases.
    author: srath
    """
    def enable_tunnel_settings(self):
        rest_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        rest_data["overwriteExistingTunnels"] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, rest_data)
        time.sleep(10)
        self.step.genStep("Change Overlay Manager Settings tunnel to ipsec udp")
        data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        for i, info in enumerate(data["settings"]):
            data["settings"][info]["mode"] = "ipsec_udp"
        res = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, data)
        self.step.genInfo("Overlay Manager Settings tunnel to ipsec udp: %s" % res)

    def test_aa_ipsla_phase2_setup(self):
        self.enable_tunnel_settings()
        self.DeleteallBGP()
        self.DeleteVTI()
        self.DeleteThirdpartyTunnel()
        time.sleep(30)
        self.starthttpservice()
        self.systemVxoaIPSLATemp(create_tp_tunnel=True, create_vti=True, create_bgp=True, conf_ipsla=False, check_ipsla_state=False, change_int_state=False, check_action=False, create_loss=False, create_delay=False, delete_ipsla=False)