import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_cloud_separate_stats_db,
    pytest.mark.test_tc05_cloud_stats_collection_max_appliances,
    pytest.mark.skip()
]
class Test05CloudStatsCollectionMaxAppliances(SystemVxoaCloudStatsDBTemp, TestCase):
    """
    GMS-22335: Testcase to set max appliances per stats collector
    author: mchavda
    Category/group: systemtest_cloud_stats_db
    Feature: cloud separate stats db
    Supported GMS version: 9.2.x
    Test steps:
    1. Add check for appliance supports cloud stats db
    2. Get details of default max appliance per SC
    3. Configure max appliances per SC
    4. Verify max appliances which set in step 3
    5. Revert max appliances per SC to default config
    """

    def test_tc05_cloud_stats_collection_max_appliances(self):

        isCloudStatsUnsupportedApp = self.getStatsCollectionUnsupportedAppliance()
        assert_true(isCloudStatsUnsupportedApp == [], "Appliances not supported cloud stats collection")

        maxAppliances = self.getStatsCollectionMaxAppliance()
        self.step.genInfo("Max appliances per stats collector: {}".format(maxAppliances['maxAppliancesPerStatsCollector']))
        assert_true(maxAppliances['maxAppliancesPerStatsCollector'] == 200)

        resp = self.configStatsCollectionMaxAppliance(max_appliances=200)
        self.step.genInfo(resp)
        maxAppliances = self.getStatsCollectionMaxAppliance()
        self.step.genInfo("Max appliances per stats collector: {}".format(maxAppliances['maxAppliancesPerStatsCollector']))
        assert_true(maxAppliances['maxAppliancesPerStatsCollector'] == 20)

        self.configStatsCollectionMaxAppliance(max_appliances=200)
        axAppliances = self.getStatsCollectionMaxAppliance()
        self.step.genInfo(
            "Max appliances per stats collector: {}".format(maxAppliances['maxAppliancesPerStatsCollector']))
        assert_true(maxAppliances['maxAppliancesPerStatsCollector'] == 200)
