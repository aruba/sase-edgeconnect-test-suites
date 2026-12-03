import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_cuseeme
]
class TestAVCAppNameCuseeme(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3926:Verify Built-in applications:cuseeme
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['sname_cuseeme'][0]
        self.ports = self.drive_data['sname_cuseeme'][2]

    def test_AVCAppNameCuseeme(self):
        self.systemVxoaOverlaysAVC()
