import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_dhcp_server_vrf_temp import SystemVxoaDhcpServerVrfTemp

pytestmark = [
    pytest.mark.dhcp_server_vrf,
    pytest.mark.test_zz_dhcp_server_vrf_teardown
]
class TestZzDhcpServerVrfTearDown(SystemVxoaDhcpServerVrfTemp, TestCase):
    """
    Teardown for dhcp server with vrf testcases.
    author: sselvarajan

    Delete segments
    Disable VRF
    """
    def init(self):
        pass

    def test_zz_dhcp_server_vrf_teardown(self):
        if self.beyond9010:
            self.vrf_init()
            self.delete_segments()
            self.disable_vrf()
