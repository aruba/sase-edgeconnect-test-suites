import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multi_regions_aaa_setup,
    pytest.mark.Multi_Region_Vrf,
    pytest.mark.Multi_Region_CFD
]
class test_multi_regions_aaa_setup(SystemVxoaMultiRegionsTemp, TestCase):
    """
    Setup for Multi-Regions Subnet Sharing Test Cases.

    author: yizhang
    """

    def init(self):
        # Default topology for testing: Regional Hub & Spoke
        self.tunnels_up_count = [3, 3, 2, 4, 1, 1]
        self.sp_names = ['a1', 'a2', 'a3', 'c1', 'c2', 'c3']

    def test_multi_regions_aaa_setup(self):
        self.addLabels()
        self.enableRegionalRouting()
        self.unassignRegions()
        self.removeRegions()
        self.addRegions()
        self.assignRegions()

        self.gms_rest.removeApplyOverlay()
        time.sleep(60)
        self.configureHubs()
        self.removeOverlayMrss()
        self.applyOverlay()

        self.verifyTunnelsUp()
        self.delStaticRoutes()
