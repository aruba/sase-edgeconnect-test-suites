import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.test_avc_app_name_cifs_smb
]
class TestAVCAppNameCifsSmb(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3902:Verify Built-in applications:cifs_smb
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_cifs_smb'][0]
        self.ports = self.drive_data['name_cifs_smb'][2]

    def test_AVCAppNameCifsSmb(self):
        self.systemVxoaOverlaysAVC()
