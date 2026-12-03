import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_cloud_separate_stats_db,
    pytest.mark.test_tc03_cloud_stats_collection_status
]
class Test03CloudStatsCollectionStatus(SystemVxoaCloudStatsDBTemp, TestCase):
    """
    GMS-22333: Testcase to check cloud stats collection status
    Script is updated due to GMS-27137, Disk usage value should be empty dict in case of cloud orch/stats collector
    author: mchavda
    Category/group: systemtest_cloud_stats_db
    Feature: cloud separate stats db
    Supported GMS version: 9.2.x
    Test steps:
    1. Add check for appliance supports cloud stats db
    2. Get status of stats collector
    3. Verify the status of sc
    """

    def test_tc03_cloud_stats_collection_status(self):

        isCloudStatsUnsupportedApp = self.getStatsCollectionUnsupportedAppliance()
        assert_true(isCloudStatsUnsupportedApp == [], "Appliances not supported cloud stats collection")

        isUp = self.getStatsCollectionStatus()
        self.step.genInfo(isUp)
        # Old - {'scToApplianceCount': {'2': 2}, 'diskUsage': {'2': -1}, 'reachability': {'2': False}}
        # New - {"scToApplianceCount": {"2": 2}, "diskUsage": {}, "reachability": {"2": "True"}}  # GMS-27137
        assert_true(isUp['scToApplianceCount']['2'] == 2)
        assert_true(isUp['diskUsage'] == {})  # replaced -1 to {} dict in case of cloud stats collector 9.5.0, 9.4.3, 9.5.1
        assert_true(isUp['reachability']['2'])
