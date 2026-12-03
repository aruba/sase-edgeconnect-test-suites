import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_lotus_notes
]
class TestAVCAppNameLotusNotes(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4002:Verify Built-in applications:lotus_notes
    author: jiel
    """
    def init(self):
        self.app_name = self.drive_data['name_lotus_notes'][0]
        self.ports = self.drive_data['name_lotus_notes'][2]

    def test_AVCAppNameLotusNotes(self):
        self.systemVxoaOverlaysAVC()
