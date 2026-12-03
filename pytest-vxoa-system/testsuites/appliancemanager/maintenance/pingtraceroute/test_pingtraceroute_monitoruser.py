import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.pingtraceroute,
    pytest.mark.test_pingtraceroute_monitoruser,
    pytest.mark.monitoruser
]
class TestPingTracerouteMonitoruser(VxoaMonitorUserTemp,unittest.TestCase):
    """
    Verify monitor user can not execute ping/traceroute
    author: rwei
    """
    def init(self):
        self.page = PingTraceroute()
        self.basic_element = {"self.page.be.inputbox(ui_name=self.page.el['inputbox def_ip_hostname'], ignore_hidden=True)":self.drive_data['ip_hostname'][0]}
        self.apply_btn = self.page.el['button def_start']
        
    def verify(self):
        self.step.genStep('There is no output.')
        assert_false(self.page.be.textarea(ui_name=self.page.el['textarea def_output']).value)
    
    def after(self):
        self.page.be.button(ui_name=self.page.el['button def_traceroute']).click(1)
        self.config()
        self.step.genStep('Click %s button.' % self.apply_btn)
        self.page.be.button(ui_name=self.apply_btn).click(1)
        self.step.genStep('Verify message "%s" is displayed.' % self.page.be.el['common_element']['text no_permission'])
        assert_true(self.page.be.text(ui_name=self.page.be.el['common_element']['text no_permission']).is_displayed())
        self.verify()
    
    def test_PingTracerouteMonitoruser(self):
        self.vxoaMonitorUserTemp()
