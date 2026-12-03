import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_smooth_migration,
    pytest.mark.test_aa_vrf_zbf_smooth_migration_setup
]
class TestVrfZbfSmoothMigrationSetup(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-57482: Setup for vrf zbf smooth migration test cases.
    Features: VRF, ZBF, Firewall, Security policy
    author: Anil Rao
    """

    def test_aa_vrf_zbf_smooth_migration_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.createBIO_vrf()
        self.applyBIO(BIO=self.Catchall, sps=[self.sp1, self.sp2])
