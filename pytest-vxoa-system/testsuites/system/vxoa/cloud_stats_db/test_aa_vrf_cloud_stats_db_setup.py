import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cloud_separate_stats_db,
    pytest.mark.test_aa_vrf_cloud_stats_db_setup
]
class TestCloudStatsDBSetup(SystemVxoaCloudStatsDBTemp, TestCase):
    """
    GMS-22330: Testcase to setup configuration for cloud stats db.
    author: mchavda
    Category/group: systemtest_cloud_stats_db
    Feature: cloud separate stats db
    Supported GMS version: 9.2.x
    Test steps:
    1. Add segments(blue, red)
    2. Enable subnet sharing for VRF
    3. Update deployment profile to default config
    """

    def test_aa_vrf_cloud_stats_db_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
