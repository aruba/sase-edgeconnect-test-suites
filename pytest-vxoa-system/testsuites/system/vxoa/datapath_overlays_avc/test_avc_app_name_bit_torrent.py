import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_bit_torrent
]
class TestAVCAppNameBitTorrent(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-3898:Verify Built-in applications:bit_torrent
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_bit_torrent'][0]
        self.ports = self.drive_data['name_bit_torrent'][2]

    def test_AVCAppNameBitTorrent(self):
        self.systemVxoaOverlaysAVC()
