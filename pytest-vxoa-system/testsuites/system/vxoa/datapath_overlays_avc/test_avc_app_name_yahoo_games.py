import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_yahoo_games
]
class TestAVCAppNameYahooGames(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4097:Verify Built-in applications:yahoo_games
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_yahoo_games'][0]
        self.ports = self.drive_data['name_yahoo_games'][2]

    def test_AVCAppNameYahooGames(self):
        self.systemVxoaOverlaysAVC()
