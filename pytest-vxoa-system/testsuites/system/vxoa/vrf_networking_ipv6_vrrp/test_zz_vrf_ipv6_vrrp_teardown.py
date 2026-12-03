import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_dhcpv6_temp import SystemVxoaVrfDHCPv6Temp


pytestmark = [
    pytest.mark.system_vxoa_vrf_vrrp_ipv6,
    pytest.mark.test_zz_vrf_ipv6_vrrp_teardown
]
class TestZzVrfIPv6VRRPTeardon(SystemVxoaVrfDHCPv6Temp,TestCase):
    """
    Teardown
    Supported Version: <redacted-ip>+
    author: npadala

    steps:
        1. Remove the default Overaly Association then delete overlay.
        2. Disable the segmentation.

    """

    def setUp(self):
        self.base_init()
        self.base_vrfs = self.drive_data['dep_vrfs']
        self.base_zones = self.drive_data['dep_zones']

    def test_zz_vrf_ipv6_zbf_teardown(self):
        self.delete_segments()
        self.disable_vrf()

    def tearDown(self):
        pass