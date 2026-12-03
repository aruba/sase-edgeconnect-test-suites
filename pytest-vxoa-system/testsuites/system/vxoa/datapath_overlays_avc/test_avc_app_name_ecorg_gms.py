import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_ecorg_gms
]
class TestAVCAppNameEcorgGms(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4042:Verify Built-in applications:ecorg_gms
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_ecorg_gms'][0]
        self.ports = self.drive_data['name_ecorg_gms'][2]

    def test_AVCAppNameEcorgGms(self):
        self.systemVxoaOverlaysAVC()
