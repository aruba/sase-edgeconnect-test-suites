import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_sap,
    pytest.mark.skip()
]
class TestAVCAppNameSap(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4037:Verify Built-in applications:sap
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_sap'][0]
        self.ports = self.drive_data['name_sap'][2]

    def test_AVCAppNameSap(self):
        self.systemVxoaOverlaysAVC()
