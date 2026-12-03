import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_printer
]
class TestAVCAppNamePrinter(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4030:Verify Built-in applications:printer
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_printer'][0]
        self.ports = self.drive_data['name_printer'][2]

    def test_AVCAppNamePrinter(self):
        self.systemVxoaOverlaysAVC()
