import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.pingtraceroute,
    pytest.mark.test_pingtraceroute_default_view
]
class TestPingTracerouteDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of Ping/Traceroute
    author: rwei
    """
    def init(self):
        self.page = PingTraceroute()
        self.exp_btn_status = {self.page.el['button def_start']: False, self.page.el['button def_cancel']: False}
    
    def verify_title(self):
        self.step.genStep("Verify the title is '%s'." % self.page.el['text title'])
        assert_true(self.page.el['text title'] in self.page.be.icon(attr=self.page.el['section title']).text)
    
    def after(self):
        self.step.genStep("Verify the 'Ping' button is active")
        section1 = self.page.be.icon(attr=self.page.el['icon fetchfilter']).xpath
        act_btn1 = self.page.be.icon(attr=self.page.be.el['common_element']['icon active_status'], section=section1).text
        assert_equal(act_btn1, self.page.el['button def_ping'])
        
        self.step.genStep("Verify the 'Output' textarea is readonly")
        assert_equal(self.page.be.textarea(ui_name=self.page.el['textarea def_output']).loc.get_attribute('readonly'), 'true')
    
    def test_PingTracerouteDefaultView(self):
        self.vxoaDefaultViewTemp()
