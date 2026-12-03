import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_cloud_separate_stats_db,
    pytest.mark.test_tc02_disable_legacy_stats_collection,
    pytest.mark.skip()
]
class Test02DisableLegacyStatsCollection(SystemVxoaCloudStatsDBTemp, TestCase):
    """
    Disabled this testcase due to DEV-8871 - Legacy cloud stats collector should only be disabled by devops team
    GMS-22332: Testcase to disable legacy stats collection. add check of unsupported appliance
    author: mchavda
    Category/group: systemtest_cloud_stats_db
    Feature: cloud separate stats db
    Supported GMS version: 9.2.x
    Test steps:
    1. Add check for appliance supports cloud stats db
    2. Check if legacy cloud stats db already disabled or not
    3. if not, configure disabled stats collection
    4. Verify the output of disabled legacy stats collection
    """

    def test_tc02_disable_legacy_stats_collection(self):

        isCloudStatsUnsupportedApp = self.getStatsCollectionUnsupportedAppliance()
        assert_true(isCloudStatsUnsupportedApp == [], "Appliances not supported cloud stats collection")

        isEnabled = self.getStatsCollectionMigrationStatus()
        if isEnabled['legacyStatsCollectionDisabled'] == False:
            out = self.disableLegacyStatsCollection()
            assert_true(out['legacyStatsCollectionDisabled'])
            self.step.genInfo(out)
        else:
            assert_true(isEnabled['legacyStatsCollectionDisabled'])
