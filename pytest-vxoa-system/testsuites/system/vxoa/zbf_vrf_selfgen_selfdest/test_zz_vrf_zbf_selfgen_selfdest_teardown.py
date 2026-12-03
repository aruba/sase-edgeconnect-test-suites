import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_zz_vrf_zbf_selfgen_selfdest_teardown
]
class TestVrfZbfSelfgenSelfdestTeardown(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-58430: Teardown section for vrf zbf selfgen selfdest test cases.
    Features: VRF, ZBF, Selfgen, Selfdest, Firewall, Security policy
    author: Anil Rao
    """

    def test_zz_vrf_zbf_selfgen_selfdest_teardown(self):
        self.removeBIO()
        self.delete_segments()
