import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_cloud_separate_stats_db,
    pytest.mark.test_tc07_cloud_stats_collection_reachability_status
]
class Test07CloudStatsCollectionReachabilityStatus(SystemVxoaCloudStatsDBTemp, TestCase):
    """
    GMS-22337: Testcase to verify cloud stats collection reachability status
    author: mchavda
    Category/group: systemtest_cloud_stats_db
    Feature: cloud separate stats db
    Supported GMS version: 9.2.x
    Test steps:
    1. Add check for appliance supports cloud stats db
    2. Verify all appliances are reachable to cloud sc
    """

    def test_tc07_cloud_stats_collection_reachability_status(self):

        isCloudStatsUnsupportedApp = self.getStatsCollectionUnsupportedAppliance()
        assert_true(isCloudStatsUnsupportedApp == [], "Appliances not supported cloud stats collection")

        isUp = self.getStatsCollectionStatus()
        # {'scToApplianceCount': {'2': 2}, 'diskUsage': {'2': -1}, 'reachability': {'2': False}}
        assert_true(isUp['reachability']['2'])
