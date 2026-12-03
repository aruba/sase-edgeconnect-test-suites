import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.FIPS_Regression,
    pytest.mark.FIPS_Regression_VRF,
    pytest.mark.test_avc_app_name_zerto_mgmt_FIPS
]
class TestAVCAppNameZertoMgmt(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4099:Verify Built-in applications:zerto_mgmt
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_zerto_mgmt'][0]
        self.ports = self.drive_data['name_zerto_mgmt'][2]
        self.skip_errors = True

    def test_AVCAppNameZertoMgmt(self):
        self.systemVxoaOverlaysAVC()
