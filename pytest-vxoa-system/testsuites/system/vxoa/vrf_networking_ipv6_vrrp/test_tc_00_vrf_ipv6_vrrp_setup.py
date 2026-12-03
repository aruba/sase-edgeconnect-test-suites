import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_vxoa_vrf_vrrp_ipv6,
    pytest.mark.test_tc_00_vrf_ipv6_vrrp_setup
]
class TestTc00VrfIPV6VRRPSetup(SystemVxoaVrfVRRPIPv6Temp, TestCase):
    """
    VRF IPv6 VRRP setup

    Supported Version: <redacted-ip>+
    author: npadala

    steps:
        1. Add segments.
        2. Enable subnet sharing for VRF.
        3. Update deployment.
        4. Remove the default Overlay Association then delete overlay.
        5. Remove zones.

    """

    def setUp(self):
        self.base_init()
        self.base_vrfs = self.drive_data['dep_vrfs']
        self.base_zones = self.drive_data['dep_zones']

    def test_00_vrf_ipv6_vrrp_setup(self):
        self.add_segments(self.all_segments[1:])
        segments = self.get_segments()
        self.step.genInfo("Available segments: %s" % segments)
        assert_true(all(seg in [seg_details['name'] for seg_details in segments] for seg in self.all_segments),
                    "Unable to find added segment")
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], interfaces=self.drive_data['ecva_interfaces'],
                                           labels=self.drive_data['ecva_labels'], vrfs=self.drive_data['ecva_vrfs'])
        self.update_deployment_profile_vrf(self.sps[2], interfaces=self.drive_data['ecvc_interfaces'],
                                           labels=self.drive_data['ecvc_labels'], vrfs=self.drive_data['ecvc_vrfs'])
        self.removeBIO()

