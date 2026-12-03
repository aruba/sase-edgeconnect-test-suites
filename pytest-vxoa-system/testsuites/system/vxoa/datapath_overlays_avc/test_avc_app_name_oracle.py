import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.test_avc_app_name_oracle
]
class TestAVCAppNameOracle(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4023:Verify Built-in applications:oracle
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_oracle'][0]
        self.ports = self.drive_data['name_oracle'][2]

    def test_AVCAppNameOracle(self):
        self.systemVxoaOverlaysAVC()
