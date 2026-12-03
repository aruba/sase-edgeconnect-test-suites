import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc,
    pytest.mark.test_avc_app_name_printer_pdl
]
class TestAVCAppNamePrinterPdl(SystemVxoaOverlaysAVC,TestCase):
    """
    vxoa-4031:Verify Built-in applications:printer_pdl
    author: xkong
    """
    def init(self):
        self.app_name = self.drive_data['name_printer_pdl'][0]
        self.ports = self.drive_data['name_printer_pdl'][2]

    def test_AVCAppNamePrinterPdl(self):
        self.systemVxoaOverlaysAVC()
