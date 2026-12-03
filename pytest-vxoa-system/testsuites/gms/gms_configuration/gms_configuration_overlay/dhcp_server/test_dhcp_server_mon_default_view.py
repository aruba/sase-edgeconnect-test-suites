import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.dhcp_server,
    pytest.mark.test_dhcp_server_mon_default_view,
    pytest.mark.sanity_test
]
class TestDhcpServerMonDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Dhcp Server Monitoring Report
    author: llei
    """
    def init(self):
        self.report = ConfDhcpServer(False)
        self.tab = TabNav()
        self.exp_btn_status = {self.report.el['button def_refresh']:True, self.report.el['button def_save']:False, self.report.el['button def_cancel']:False}
        self.el_section = self.report.el['text def_dhcp_pool_resvervations']
        
    def before(self):
        self.step.genStep('Click on button "%s" to change view.' % self.report.el['button def_mon'])
        self.report.be.button(ui_name=self.report.el['button def_mon']).click(1)
        self.step.genStep("Verify '%s' view is selected." % self.report.el['button def_mon'])
        assert_true(self.report.be.el['common_element']['icon active_status'] in self.report.be.button(ui_name=self.report.el['button def_mon']).loc.get_attribute('class'))
    
    def test_dhcpServerMonDefaultView(self):
        self.reportDefaultViewTemp()
