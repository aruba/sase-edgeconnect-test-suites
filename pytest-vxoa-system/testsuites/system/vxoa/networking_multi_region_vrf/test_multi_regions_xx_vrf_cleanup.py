import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multi_regions_xx_vrf_cleanup,
    pytest.mark.Multi_Region_Vrf
]
class test_multi_regions_xx_vrf_cleanup(SystemVxoaMultiRegionvrf, TestCase):
    """
    """

    def test_multi_regions_xx_vrf_cleanup(self):
        #self.update_deployment_profile_vrf(self.sps[1])
        #self.update_deployment_profile_vrf(self.sps[7])
        #self.update_deployment_profile_vrf(self.sps[6])
        self.delete_segments()
        self.disable_vrf()
