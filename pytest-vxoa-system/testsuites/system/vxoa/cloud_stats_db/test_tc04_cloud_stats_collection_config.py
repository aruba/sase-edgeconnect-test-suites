import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_cloud_separate_stats_db,
    pytest.mark.test_tc04_cloud_stats_collection_config
]
class Test04CloudStatsCollectionConfig(SystemVxoaCloudStatsDBTemp, TestCase):
    """
    GMS-22334: Testcase to check cloud stats collection configured
    author: mchavda
    Category/group: systemtest_cloud_stats_db
    Feature: cloud separate stats db
    Supported GMS version: 9.2.x
    Test steps:
    1. Add check for appliance supports cloud stats db
    2. Get configuration of stats collector
    3. Verify the configuration of sc
    """

    def test_tc04_cloud_stats_collection_config(self):

        isCloudStatsUnsupportedApp = self.getStatsCollectionUnsupportedAppliance()
        assert_true(isCloudStatsUnsupportedApp == [], "Appliances not supported cloud stats collection")

        isConfigured = self.getStatsCollectionConfig()
        self.step.genInfo("Number of stats collectors: {}".format(len(isConfigured)))
        assert_true(len(isConfigured) > 0, "Cloud stats collector not configured")
