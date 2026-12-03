import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multi_regions_zzz_cleanup,
    pytest.mark.Multi_Region_Vrf,
    pytest.mark.Multi_Region_CFD
]
class test_multi_regions_zz_cleanup(SystemVxoaMultiRegionsTemp, TestCase):
    """
    Teardown for Multi-Regions Subnet Sharing Test Cases.

    author: yizhang
    """

    def init(self):
        self.sp_names = ['a1', 'a2', 'a3', 'c1', 'c2', 'c3']

    def test_multi_regions_zz_cleanup(self):
        self.enableRegionalRouting(enable=False)
        self.unassignRegions()
        self.removeRegions()

        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.restoreHubs()
