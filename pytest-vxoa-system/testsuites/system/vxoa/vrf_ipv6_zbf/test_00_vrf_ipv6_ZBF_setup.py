import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_dhcpv6_temp import SystemVxoaVrfDHCPv6Temp


pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_ipv6_zbf,
    pytest.mark.test_00_vrf_IPv6_ZBF_setup
]
class Test00VrfIPV6ZbfSetup(SystemVxoaVrfDHCPv6Temp,TestCase):
    """
    TE-937 setup
    Description: verfiying the DHCPv6 address recived from the VR1 acting as the DHCPv6 server.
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

    def test_00_vrf_ipv6_zbf_setup(self):
        self.add_segments(self.all_segments[1:])
        segments = self.get_segments()
        self.step.genInfo("Available segments: %s" % segments)
        assert_true(all(seg in [seg_details['name'] for seg_details in segments] for seg in self.all_segments),
                    "Unable to find added segment")
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], interfaces=self.drive_data['ecva_interfaces'],
                                           labels=self.drive_data['ecva_labels'], vrfs=self.drive_data['ecva_vrfs'])
        self.update_deployment_profile_vrf(self.sps[1], interfaces=self.drive_data['ecvb_interfaces'],
                                           labels=self.drive_data['ecvb_labels'], vrfs=self.drive_data['ecvb_vrfs'])
        self.removeBIO()
        self.remove_zones()
        self.zones_eeenable()


    def tearDown(self):
        pass   