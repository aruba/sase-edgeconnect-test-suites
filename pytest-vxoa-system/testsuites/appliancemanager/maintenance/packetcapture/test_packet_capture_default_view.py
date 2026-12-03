import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.packetcapture,
    pytest.mark.TestPacketCaptureDefaultView
]
class TestPacketCaptureDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of 'Packet Capture' is correct.
    author: tzhao
    """
    def init(self):
        self.page = PacketCapture()
        self.exp_btn_status = {self.page.el['button def_start']:True, self.page.el['button def_stop']:False, self.page.el['button def_download']:False}
    
    def verify_title(self):
        self.step.genStep("Verify the title is '%s'." % self.page.el['text title'])
        assert_true(self.page.el['text title'] in self.page.be.icon(attr=self.page.el['section title']).text)
    
    def test_PacketCaptureDefaultView(self):
        self.vxoaDefaultViewTemp()

    def before(self):
        self.page.tb.delete()
        assert_equal(self.page.be.inputbox(ui_name=self.page.el['inputbox def_max_num'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).value, self.drive_data['max_num_default'][0])
        assert_equal(self.page.be.inputbox(ui_name=self.page.el['inputbox def_port'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).loc.get_attribute('placeholder'), 'optional')
        assert_equal(self.page.be.inputbox(ui_name=self.page.el['inputbox def_ip'], section=self.page.be.icon(attr=self.page.el['icon capture']).xpath).loc.get_attribute('placeholder'), 'optional')
        
