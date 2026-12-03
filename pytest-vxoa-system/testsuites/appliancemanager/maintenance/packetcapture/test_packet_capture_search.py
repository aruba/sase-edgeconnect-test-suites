import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.packetcapture,
    pytest.mark.TestPacketCaptureSearch
]
class TestPacketCaptureSearch(VxoaTableSearchTemp, unittest.TestCase):
    """
    Verify the Search function of 'Packet Capture' works well.
    author: tzhao
    """
    def init(self):
        self.page = PacketCapture()

    def test_PacketCaptureSearch(self):
        self.vxoaTableSearchTemp()

    def before(self):
        time.sleep(3)
        for i in range(3):
            self.page.be.button(ui_name=self.page.el['button def_start']).click(10)
            self.page.be.button(ui_name=self.page.el['button def_stop']).click(3)
        Sel().refresh()
        time.sleep(10)
            
    def restore(self):
        self.page.tb.delete()
