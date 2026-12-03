import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf,
    pytest.mark.test_zz_vrf_zbf_teardown
]
class TestVrfZbfTeardown(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-56413: Teardown section for vrf zbf test cases.
    Features: VRF, ZBF, Firewall, Security policy
    author: Anil Rao
    """

    def test_zz_vrf_zbf_teardown(self):
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()