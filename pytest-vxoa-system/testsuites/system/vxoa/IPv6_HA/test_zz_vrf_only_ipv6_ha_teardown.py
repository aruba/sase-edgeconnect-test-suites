import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.single_stack_ipv6_edge_HA,
    pytest.mark.single_stack_ipv6_edge_HA_mini,
    pytest.mark.test_zz_vrf_only_ipv6_ha_teardown
]
class TestVrfOnlyIpv6HaTeardown(SystemVxoaIPv6HaSegmentationTemp, TestCase):
    """
    SPATMN-7875: Clear configurations for only ipv6 segment edge HA.
    author: mchavda
    Category/group: vxoa_vrf_single_stack_ipv6_edge_HA
    Feature: Single stack IPv6 Edge HA
    Supported version: 9.6.0 & above
    Test steps:
        1. Remove BIO configuration.
        2. Delete VRRP configuration.
        3. Delete created segments.
    """

    def test_zz_vrf_only_ipv6_ha_teardown(self):
        self.removeBIO()
        self.delete_vrrp(self.nepk1)
        self.delete_vrrp(self.nepk2)
        self.remove_zones()
        self.delete_segments()
        self.unconfig_hub()

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)