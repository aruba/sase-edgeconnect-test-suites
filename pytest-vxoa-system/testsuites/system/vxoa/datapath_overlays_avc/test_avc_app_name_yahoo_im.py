import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_yahoo_im
]
class TestAVCAppNameYahooIm(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4098:Verify Built-in applications:yahoo_im
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_yahoo_im'][0]
        self.ports = self.drive_data['name_yahoo_im'][2]

    def test_AVCAppNameYahooIm(self):
        self.systemVxoaOverlaysAVC()
