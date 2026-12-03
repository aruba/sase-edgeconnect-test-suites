import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_smtps
]
class TestAVCAppNameSmtps(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4071:Verify Built-in applications:smtps
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_smtps'][0]
        self.ports = self.drive_data['name_smtps'][2]

    def test_AVCAppNameSmtps(self):
        self.systemVxoaOverlaysAVC()
