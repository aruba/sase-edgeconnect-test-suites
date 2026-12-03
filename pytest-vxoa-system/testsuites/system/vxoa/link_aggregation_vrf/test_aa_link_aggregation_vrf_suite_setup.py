import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_link_aggregation_vrf,
    pytest.mark.test_aa_link_aggregation_vrf_suite_setup
]
class TestAALinkAggregationVrfSuiteSetup(SystemLinkAggregationTemp, TestCase):
    """
    VXOA-59765: Testcase to setup environment for link aggregation vrf Feature Test.
    author: gboga
    """

    def init(self):
        self.default_segment = ["Default"]
        self.vrfs_sp1 = [self.default_segment[0], self.default_segment[0]]
        self.vrfs_sp2 = [self.default_segment[0], self.default_segment[0]]

    def test_aa_link_aggregation_vrf_suite_setup(self):
        self.add_segments(self.all_segments)
        segments = self.get_segments()
        self.step.genInfo("Available segments: %s" % segments)
        assert_true(all(seg in [seg_details['name'] for seg_details in segments] for seg in self.all_segments), "Unable to find added segment")

        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs_sp1, zones=self.zones)
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs_sp2, zones=self.zones)

    def tearDown(self):
        self.step.genInfo("teardown")

