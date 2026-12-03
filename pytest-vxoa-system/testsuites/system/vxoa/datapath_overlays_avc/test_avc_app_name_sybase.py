import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_sybase
]
class TestAVCAppNameSybase(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4080:Verify Built-in applications:sybase
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_sybase'][0]
        self.ports = self.drive_data['name_sybase'][2]

    def test_AVCAppNameSybase(self):
        self.systemVxoaOverlaysAVC()
