import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.dhcp_server,
    pytest.mark.test_dhcp_server_con_default_view,
    pytest.mark.sanity_test
]
class TestDhcpServerConDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Dhcp Server Configuration Report
    author: llei
    """
    def init(self):
        self.report = ConfDhcpServer(True)
        self.tab = TabNav()
        self.exp_btn_status = {self.report.el['button def_refresh']:True, self.report.el['button def_save']:False, self.report.el['button def_cancel']:False}
        
    def before(self):
        self.step.genStep("Verify '%s' view is selected." % self.report.el['button def_con'])
        assert_true(self.report.be.el['common_element']['icon active_status'] in self.report.be.button(ui_name=self.report.el['button def_con']).loc.get_attribute('class'))
    
    def after(self):
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton dhcp_relay'],ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_container']).xpath).is_displayed()
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton dhcp_server'],ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_container']).xpath).is_displayed()
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton no_dhcp'],ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_container']).xpath).is_displayed()
        
    def test_dhcpServerConDefaultView(self):
        self.reportDefaultViewTemp()
