import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_dhcpv6_temp import SystemVxoaVrfDHCPv6Temp


pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_ipv6_zbf,
    pytest.mark.test_zz_vrf_IPv6_ZBF_teardown
]
class TestZzVrfIPV6ZbfTeardon(SystemVxoaVrfDHCPv6Temp,TestCase):
    """
    TE-937 Teardown
    Supported Version: <redacted-ip>+
    author: Jkumar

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