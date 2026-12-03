import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.dhcp_server,
    pytest.mark.test_dhcp_server_con_cancel
]
class TestDhcpServerConCancel(unittest.TestCase):
    """
    Verify 'Cancel' can work well --  Dhcp Server Configuration Report
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.gms_menu = Menu()
        self.report = ConfDhcpServer(True)
        
    def test_dhcpServerConCancel(self):
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.step.genStep("Select DHCP Relay")
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton dhcp_relay'],ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_container']).xpath).click(1)
        
        self.step.genStep("Change setting")
        ip_list = genIpAddr(1)
        destination_dhcp_server = ip_list[0]
        self.report.be.textarea(ui_name=self.report.el['textarea def_destination_dhcp_server'], section=self.report.be.icon(attr=self.report.el['icon dhcp_relay_icon']).xpath, axes="following-sibling",ignore_hidden=True).set(destination_dhcp_server)
        
        ran_list = self.report.be.select(ui_name=self.report.el['select def_option_82_policy'], ignore_hidden=True).options
        opt82Policy = random.choice(ran_list)
        self.report.be.select(ui_name=self.report.el['select def_option_82_policy'], ignore_hidden=True).set(opt82Policy)
        
        self.step.genStep("Click the 'save' button")
        self.report.be.button(ui_name=self.report.el['button def_save']).click()
        assert_true(self.report.be.text(ui_name=self.report.el['text save_suc_message']).is_displayed())
        
        ip_list = genIpAddr(1)
        destination_dhcp_server_inva = ip_list[0]
        self.report.be.textarea(ui_name=self.report.el['textarea def_destination_dhcp_server'], section=self.report.be.icon(attr=self.report.el['icon dhcp_relay_icon']).xpath,axes="following-sibling",ignore_hidden=True).set(destination_dhcp_server_inva)
        
        ran_list = self.report.be.select(ui_name=self.report.el['select def_option_82_policy'], ignore_hidden=True).options
        opt82Policy_ui_inva = random.choice(ran_list)
        self.report.be.select(ui_name=self.report.el['select def_option_82_policy'], ignore_hidden=True).set(opt82Policy_ui_inva)
        
        self.step.genStep("Click the 'cancel' button")
        self.report.be.button(ui_name=self.report.el['button def_cancel']).click()
        
        self.step.genStep("Verify the Rest data has been updated")
        rest_data = getGmsRestSession(GmsRestURL.DHCPCONFIG)
        self.step.genInfo("rest_data === %s" %rest_data)
        
        destination_dhcp_server_rest = rest_data["relayConfig"]["destDhcpServer"]
        assert_equal(destination_dhcp_server_rest, destination_dhcp_server)
        
        opt82Policy_rest = rest_data["relayConfig"]["opt82Policy"]
        assert_equal(opt82Policy_rest, opt82Policy)
        
        self.step.genStep("Verify the data doesn't change in UI")
        destination_dhcp_server_ui = self.report.be.textarea(ui_name=self.report.el['textarea def_destination_dhcp_server'], section=self.report.be.icon(attr=self.report.el['icon dhcp_relay_icon']).xpath).value
        opt82Policy_ui = self.report.be.select(ui_name=self.report.el['select def_option_82_policy'], ignore_hidden=True).value
        assert_equal(destination_dhcp_server_rest, destination_dhcp_server_ui)
        assert_equal(opt82Policy_rest, opt82Policy_ui)
        
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
