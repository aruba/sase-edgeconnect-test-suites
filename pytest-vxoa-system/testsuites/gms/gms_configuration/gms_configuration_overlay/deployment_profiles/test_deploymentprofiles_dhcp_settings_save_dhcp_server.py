import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_dhcp_settings_save_dhcp_server
]
class TestDeploymentProfilesDhcpSettingsSaveDhcpServer(unittest.TestCase):
    """
    sel-990:Verify that user can create a deployment profile with 'DHCP Server' option selected
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dp = DeploymentProfiles()
        menu = Menu()
        menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        
    def test_deploymentProfilesDhcpSettingsSaveDhcpServer(self):
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a deployment profile %s" % name1)
        self.dp.addProfile(name1)
        
        self.step.genStep("Go to DHCP Settings")
        self.dp.be.icon(attr=self.dp.el["icon dhcp_server_icon"],ignore_hidden=True).click(1)
        
        self.step.genStep("Select Dhcp Server")
        self.dp.be.radiobutton(ui_name=self.dp.el['radiobutton ds_dhcp_server'],ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).click(1)
        mode_ui='server'
        
        self.step.genStep("Change setting")
        subnet_mask_ui = random.randint(0,32)
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox ds_subnet_mask'], axes="following-sibling",ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).set(subnet_mask_ui)
        
        start_offset_ui = random.randint(0,100)
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox ds_start_offset'], axes="following-sibling",ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).set(start_offset_ui)
        
        end_offset_ui = random.randint(0,100)
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox ds_end_offset'], axes="following-sibling",ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).set(end_offset_ui)
        
        default_lease_ui = random.randint(0,100)
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox ds_default_lease'], axes="following-sibling",ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).set(default_lease_ui)
        
        maximum_lease_ui = random.randint(0,100)
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox ds_maximum_lease'], axes="following-sibling",ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).set(maximum_lease_ui)
        
        ran_list =[True,False]
        gateway_ui = random.choice(ran_list)
        self.dp.be.checkbox(ui_name=self.dp.el['checkbox ds_default_gateway'], ignore_hidden=True, axes="following-sibling").set(gateway_ui)
        
        dns_ip_list = genIpAddr(3)
        dns_server_ui = dns_ip_list[0]+','+dns_ip_list[1]+','+dns_ip_list[2]
        self.dp.be.textarea(ui_name=self.dp.el['textarea ds_dns_server'], axes="following-sibling",ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).set(dns_server_ui)
        
        ntp_ip_list = genIpAddr(3)
        ntp_server_ui = ntp_ip_list[0]+','+ntp_ip_list[1]+','+ntp_ip_list[2]
        self.dp.be.textarea(ui_name=self.dp.el['textarea ds_ntp_server'], axes="following-sibling",ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).set(ntp_server_ui)
        
        netbios_ip_list = genIpAddr(3)
        netbios_name_server_ui = netbios_ip_list[0]+','+netbios_ip_list[1]+','+netbios_ip_list[2]
        self.dp.be.textarea(ui_name=self.dp.el['textarea ds_netbios_name_server'], axes="following-sibling",ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).set(netbios_name_server_ui)
        
        ran_list = self.dp.be.select(ui_name=self.dp.el['select ds_netbios_node_type'], ignore_hidden=True).options
        netbios_node_type_ui = random.choice(ran_list)
        self.dp.be.select(ui_name=self.dp.el['select ds_netbios_node_type'], ignore_hidden=True, axes="following-sibling").set(netbios_node_type_ui)
        
        self.step.genStep("Click the 'ok' button")
        self.dp.be.button(ui_name=self.dp.el["button ds_ok"], section=self.dp.el['text ds_dhcp_settings']).click(2)
        self.dp.be.button(ui_name=self.dp.el["button save"], section=self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath).click()
        assert_true(self.dp.be.text(ui_name=self.dp.el['text save_suc_message']).is_displayed())
        
        self.step.genStep("Verify the Rest data has been updated")
        rest_data = getGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG)
        self.step.genInfo("rest_data === %s" %rest_data)
        
        result = self.dp.getDHCPSettingsRestDhcpServer(rest_data,name1)
        rest_result = result[0]
        self.step.genInfo("rest_result === %s" %rest_result)
        
        assert_equal(rest_result[0], mode_ui)
        assert_equal(rest_result[1], subnet_mask_ui)
        assert_equal(rest_result[2], start_offset_ui)
        assert_equal(rest_result[3], end_offset_ui)
        assert_equal(rest_result[4], str(default_lease_ui*60*60))
        assert_equal(rest_result[5], str(maximum_lease_ui*60*60))
        assert_equal(rest_result[6], gateway_ui)
        assert_equal(rest_result[7], dns_ip_list)
        assert_equal(rest_result[8], ntp_ip_list)
        assert_equal(rest_result[9], netbios_ip_list)
        assert_equal(rest_result[10], netbios_node_type_ui)
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
