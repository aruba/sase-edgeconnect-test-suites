import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_dhcp_server_vrf_temp import SystemVxoaDhcpServerVrfTemp

pytestmark = [
    pytest.mark.dhcp_server_vrf,
    pytest.mark.test_00_dhcp_server_vrf_setup
]
class Test00DhcpServerVrfSetup(SystemVxoaDhcpServerVrfTemp, TestCase):
    """
    Setup for dhcp server with VRF testcases.
    author: sselvarajan

    Enable VRF
    Add segments and subnet sharing.
    Configure overlay and verify the tunnel.
    """
    def test_00_dhcp_server_vrf_setup(self):
        if self.beyond9010:
            self.enableSubnetSharingAndAddLocal()
            self.vrf_init()
            self.enable_vrf()
            self.add_segments(self.segments)
            self.enableSubnetSharing_vrf(sps=self.sps)
