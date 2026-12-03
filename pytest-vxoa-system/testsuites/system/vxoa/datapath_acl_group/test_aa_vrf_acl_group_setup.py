import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.address_group,
    pytest.mark.service_group,
    pytest.mark.test_aa_vrf_acl_group_setup
]
class TestVrfAclGroupSetup(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-61451: Testcase to setup vrf configuration for acl group
    Author: mchavda
    Category/group: acl_group, address_group, service_group
    Feature: acl group
    Supported version: 9.1.x
    Test steps:
    1. Add segments(blue, red)
    2. Enable subnet sharing for VRF
    3. Update deployment profile to default config
    """

    def test_aa_vrf_acl_group_setup(self):
        self.tunnel_setting_ipsec_udp()
        self.deleteAllAddressGroup()
        self.deleteAllServiceGroup()
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
