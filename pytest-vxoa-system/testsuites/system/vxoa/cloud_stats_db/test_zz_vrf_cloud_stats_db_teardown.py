import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cloud_separate_stats_db,
    pytest.mark.test_zz_vrf_cloud_stats_db_teardown
]
class TestCloudStatsDBTeardown(SystemVxoaCloudStatsDBTemp, TestCase):
    """
    GMS-22338: Testcase to clear configurations for cloud stats db
    author: mchavda
    Category/group: systemtest_cloud_stats_db
    Feature: cloud separate stats db
    Supported GMS version: 9.2.x
    Test steps:
    1. Delete segments(blue, red)
    2. Remove apply overlay
    3. Delete overlay
    """

    def test_zz_vrf_cloud_stats_db_teardown(self):
        self.gmsrest.removeApplyOverlay()
        self.delete_segments()
        self.gmsrest.delOverlays()