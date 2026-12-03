import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_cloud_separate_stats_db,
    pytest.mark.test_tc06_cloud_stats_collection_unsupported_appliances
]
class Test06CloudStatsCollectionUnsupportedAppliances(SystemVxoaCloudStatsDBTemp, TestCase):
    """
    GMS-22336: Testcase to get cloud stats collection unsupported appliances
    author: mchavda
    Category/group: systemtest_cloud_stats_db
    Feature: cloud separate stats db
    Supported GMS version: 9.2.x
    Test steps:
    1. Add check for appliance supports cloud stats db
    2. Verify unsupported appliance list should be empty for cloud sc feature
    """

    def test_tc06_cloud_stats_collection_unsupported_appliances(self):

        isCloudStatsUnsupportedApp = self.getStatsCollectionUnsupportedAppliance()
        assert_true(isCloudStatsUnsupportedApp == [], "Appliances not supported cloud stats collection")
