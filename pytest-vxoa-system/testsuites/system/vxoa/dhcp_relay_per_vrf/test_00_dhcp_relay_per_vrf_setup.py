import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_dhcp_relay_per_vrf_temp import SystemVxoaDhcpRelayPerVrfTemp

pytestmark = [
    pytest.mark.dhcp_relay_per_vrf,
    pytest.mark.test_00_dhcp_relay_per_vrf_setup
]
class Test00DhcpRelayPerVrfSetup(SystemVxoaDhcpRelayPerVrfTemp, TestCase):
    """
    Setup for dhcp relay testcases.
    author: sselvarajan

    Cleanup the existing overlays.
    Enable VRF
    Add segments and subnet sharing.
    Configure overlay and verify the tunnel.
    """
    def test_00_dhcp_relay_per_vrf_setup(self):
        self.cleanup_overlays()
        if self.beyond9010:
            self.enableSubnetSharingAndAddLocal()
            self.vrf_init()
            self.enable_vrf()
            self.add_segments(self.segments)
            self.enableSubnetSharing_vrf(sps=self.sps)
        self.configOverlay()
