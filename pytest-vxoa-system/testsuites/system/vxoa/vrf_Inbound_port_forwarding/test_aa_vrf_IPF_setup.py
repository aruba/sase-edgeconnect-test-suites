import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_IPF,
    pytest.mark.test_aa_vrf_IPF_setup
]
class TestVrfIPFSetup(SystemVrfIPF, TestCase):
    """
    Setup for vrf IPF test cases.
    author: srath
    """
    def init(self):
        self.interfaces = self.apply_vrf_interfaces
        self.vrfs = ["red", "Default"]
        self.zones = ["Default", "Default"]
        self.fwmodes = ['AllowAll', 'StatefulSNAT']
        self.src_segment = "Default"
        self.dst_segment = "red"

    def test_aa_vrf_IPF_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones, fwmodes=self.fwmodes)
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.src_segment,dst_segment=self.dst_segment, action="allow")
