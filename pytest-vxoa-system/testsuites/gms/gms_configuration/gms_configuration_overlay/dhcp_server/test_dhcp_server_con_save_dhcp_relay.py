import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.dhcp_server,
    pytest.mark.test_dhcp_server_con_save_dhcp_relay
]
class TestDhcpServerConSaveDhcpRelay(unittest.TestCase):
    """
    Verify 'Save' can work well --  Dhcp Server Configuration DHCP Relay Report
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.gms_menu = Menu()
        self.report = ConfDhcpServer(True)
        
    def test_dhcpServerConSaveDhcpRelay(self):
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.step.genStep("Select DHCP Relay")
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton dhcp_relay'],ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_container']).xpath).click(1)
        mode_ui = 'relay'
        
        self.step.genStep("Change setting")
        ip_list = genIpAddr(1)
        destination_dhcp_server = ip_list[0]
        self.report.be.textarea(ui_name=self.report.el['textarea def_destination_dhcp_server'], section=self.report.be.icon(attr=self.report.el['icon dhcp_relay_icon']).xpath).set(destination_dhcp_server)
        
        ran_list =[True,False]
        opt82_ui = random.choice(ran_list)
        self.report.be.checkbox(ui_name=self.report.el['checkbox def_enable_option_82'], section=self.report.el['radiobutton dhcp_relay']).set(opt82_ui)
        
        ran_list = self.report.be.select(ui_name=self.report.el['select def_option_82_policy'], ignore_hidden=True).options
        opt82Policy_ui = random.choice(ran_list)
        self.report.be.select(ui_name=self.report.el['select def_option_82_policy'], ignore_hidden=True).set(opt82Policy_ui)
        
        self.step.genStep("Click the 'save' button")
        self.report.be.button(ui_name=self.report.el['button def_save']).click()
        assert_true(self.report.be.text(ui_name=self.report.el['text save_suc_message']).is_displayed())
        
        self.step.genStep("Verify the Rest data has been updated")
        rest_data = getGmsRestSession(GmsRestURL.DHCPCONFIG)
        self.step.genInfo("rest_data === %s" %rest_data)
        
        mode_rest = rest_data["mode"]
        assert_equal(mode_rest, mode_ui)
        
        destination_dhcp_server_rest = rest_data["relayConfig"]["destDhcpServer"]
        assert_equal(destination_dhcp_server_rest, destination_dhcp_server)
        
        opt82_rest = rest_data["relayConfig"]["opt82"]
        assert_equal(opt82_rest, opt82_ui)
        
        opt82Policy_rest = rest_data["relayConfig"]["opt82Policy"]
        assert_equal(opt82Policy_rest, opt82Policy_ui)
        
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
