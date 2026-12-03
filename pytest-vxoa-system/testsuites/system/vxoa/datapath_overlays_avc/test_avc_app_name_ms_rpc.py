import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.test_avc_app_name_ms_rpc
]
class TestAVCAppNameMsRpc(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4009:Verify Built-in applications:ms_rpc
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_ms_rpc'][0]
        self.ports = self.drive_data['name_ms_rpc'][2]

    def test_AVCAppNameMsRpc(self):
        self.systemVxoaOverlaysAVC()
