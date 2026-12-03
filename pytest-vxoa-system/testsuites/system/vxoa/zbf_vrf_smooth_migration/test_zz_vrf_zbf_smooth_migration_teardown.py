import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_smooth_migration,
    pytest.mark.test_zz_vrf_zbf_smooth_migration_teardown
]
class TestVrfZbfSmoothMigrationTeardown(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-57485: Teardown section for vrf zbf smooth migration test cases.
    Features: VRF, ZBF, Firewall, Security policy
    author: Anil Rao
    """

    def test_zz_vrf_zbf_smooth_migration_teardown(self):
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()