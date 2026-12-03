import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.datapath_overlays_avc_min_reg,
    pytest.mark.test_avc_app_name_ecorg_internal
]
class TestAVCAppNameEcorgInternal(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4043:Verify Built-in applications:ecorg_internal
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_ecorg_internal'][0]
        self.ports = self.drive_data['name_ecorg_internal'][2]

    def test_AVCAppNameEcorgInternal(self):
        self.systemVxoaOverlaysAVC()
