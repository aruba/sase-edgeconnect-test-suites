import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_3rdpartyipsec_mini_regression,
    pytest.mark.test_vrf_3rdpartyipsec_zz_teardown
]
class TestVRF3rdPartyIpsecTeardown(SystemVxoa3rdPartyIPSecTemp, SystemVxoaVRFTemp, TestCase):
    """
    Teardown for 3rd Party IPSec Test Cases.

    author: yizhang
    """
    def init(self):
        self.zs = zscalerTools()
        self.zs.login()

    def test_vrf_3rdpartyipsec_zz_teardown(self):
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        self.vrf_init()
        self.delete_segments()
        self.disable_vrf()

    def tearDown(self):
        self.zs.logout()
        self.setService([])
