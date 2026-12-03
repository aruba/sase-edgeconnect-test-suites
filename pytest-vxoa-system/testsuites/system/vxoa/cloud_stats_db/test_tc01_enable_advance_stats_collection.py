import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_cloud_separate_stats_db,
    pytest.mark.test_tc01_enable_advance_stats_collection,
    pytest.mark.skip()
]
class Test01EnableAdvanceStatsCollection(SystemVxoaCloudStatsDBTemp, TestCase):
    """
    Disabled this testcase due to DEV-8871 - New cloud stats collector should only be enabled by devops team
    GMS-22331: Testcase to enable advance stats collection. add check of unsupported appliance
    author: mchavda
    Category/group: systemtest_cloud_stats_db
    Feature: cloud separate stats db
    Supported GMS version: 9.2.x
    Test steps:
    1. Add check for appliance supports cloud stats db
    2. Check if cloud stats db already enabled or not
    3. if not, configure advance stats collection
    4. Verify the output of enable advance stats collection
    """

    def test_tc01_enable_advance_stats_collection(self):

        isCloudStatsUnsupportedApp = self.getStatsCollectionUnsupportedAppliance()
        assert_true(isCloudStatsUnsupportedApp == [], "Appliances not supported cloud stats collection")

        isEnabled = self.getStatsCollectionMigrationStatus()
        if isEnabled['advanceStatsCollectionEnabled'] == False:
            # if it already enabled, it's returning 500 error, with message "New stats collection is already enabled."
            # 500 error code is handled by urllib library code so basically it's call failure. that a reason we are calling if it's only false.
            out = self.enableAdvanceStatsCollection()
            assert_true(out['advanceStatsCollectionEnabled'])
            self.step.genInfo(out)
        else:
            assert_true(isEnabled['advanceStatsCollectionEnabled'])
