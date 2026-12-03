import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_kerberos
]
class TestAVCAppNameKerberos(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3998:Verify Built-in applications:kerberos
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_kerberos'][0]
        self.ports = self.drive_data['name_kerberos'][2]

    def test_AVCAppNameKerberos(self):
        self.systemVxoaOverlaysAVC()
