import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_link_aggregation_vrf,
    pytest.mark.test_zz_link_aggregation_vrf_suite_teardown
]
class TestAALinkAggregationVrfSuiteSetup(SystemLinkAggregationTemp, TestCase):

    """
        VXOA-59776: Testcase to cleanup environment after link aggregation Feature Test
        author: Gopi
        """

    def init(self):
        pass

    def test_zz_link_aggregation_vrf_suite_teardown(self):

        self.delete_segments()

    def tearDown(self):
        self.step.genInfo("teardown")
