import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_multi_regions,
    pytest.mark.networking_multi_regions,
    pytest.mark.test_multi_regions_zz_teardown
]
class TestMultiRegionsTearDown(SystemVxoaMultiRegionsTemp, TestCase):
    """
    Teardown for Multi-Regions Subnet Sharing Test Cases.

    author: yizhang
    """

    def init(self):
        self.sp_names = ['a1', 'a2', 'a3', 'c1', 'c2', 'c3']

    def test_multi_regions_zz_teardown(self):
        self.enableRegionalRouting(enable=False)
        self.unassignRegions()
        self.removeRegions()

        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.restoreHubs()

        self.delStaticRoutes()
        self.removeEBGP()
