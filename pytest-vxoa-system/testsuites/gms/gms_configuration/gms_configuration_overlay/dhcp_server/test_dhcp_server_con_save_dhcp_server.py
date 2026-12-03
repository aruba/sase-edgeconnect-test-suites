import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.dhcp_server,
    pytest.mark.test_dhcp_server_con_save_dhcp_server
]
class TestDhcpServerConSaveDhcpServer(unittest.TestCase):
    """
    Verify 'Save' can work well --  Dhcp Server Configuration DHCP Server Report
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.gms_menu = Menu()
        self.report = ConfDhcpServer(True)
        
    def test_dhcpServerConSaveDhcpServer(self):
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.step.genStep("Select DHCP Server")
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton dhcp_server'],ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_icon']).xpath).click(1)
        mode_ui = 'server'
        
        self.step.genStep("Change setting")
        ip_list = genIpAddr(1)
        dhcp_pool_subnet_ui = ip_list[0]
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_dhcp_pool_subnet'], axes="following-sibling", section=self.report.be.icon(attr=self.report.el['icon dhcp_server_icon']).xpath).set(dhcp_pool_subnet_ui)
        mask_ui ='24'
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_dhcp_pool_subnet'], axes="following-sibling",ignore_hidden=True, num=2,section=self.report.be.icon(attr=self.report.el['icon dhcp_server_icon']).xpath).set(mask_ui)
        
        subnet_mask_ui = random.randint(24,32)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_subnet_mask'], axes="following-sibling",ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_icon']).xpath).set(subnet_mask_ui)
        
        start_offset_ui = random.randint(0,100)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_start_offset'], axes="following-sibling",ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_icon']).xpath).set(start_offset_ui)
        
        end_offset_ui = random.randint(0,100)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_end_offset'], axes="following-sibling",ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_icon']).xpath).set(end_offset_ui)
        
        default_lease_ui = random.randint(0,100)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_default_lease'], axes="following-sibling",ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_icon']).xpath).set(default_lease_ui)
        
        maximum_lease_ui = random.randint(0,100)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_maximum_lease'], axes="following-sibling",ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_icon']).xpath).set(maximum_lease_ui)
        
        ran_list =[True,False]
        gateway_ui = random.choice(ran_list)
        self.report.be.checkbox(ui_name=self.report.el['checkbox def_default_gateway'], ignore_hidden=True, axes="following-sibling").set(gateway_ui)
        
        ip_list = genIpAddr(1)
        dns_server_ui = ip_list[0]
        self.report.be.textarea(ui_name=self.report.el['textarea def_dns_server'], axes="following-sibling",ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_icon']).xpath).set(dns_server_ui)
        
        ip_list = genIpAddr(1)
        ntp_server_ui = ip_list[0]
        self.report.be.textarea(ui_name=self.report.el['textarea def_ntp_server'], axes="following-sibling",ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_icon']).xpath).set(ntp_server_ui)
        
        ip_list = genIpAddr(1)
        netbios_name_server_ui = ip_list[0]
        self.report.be.textarea(ui_name=self.report.el['textarea def_netbios_name_server'], axes="following-sibling",ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_icon']).xpath).set(netbios_name_server_ui)
        
        ran_list = self.report.be.select(ui_name=self.report.el['select def_netbios_node_type'], ignore_hidden=True).options
        netbios_node_type_ui = random.choice(ran_list)
        self.report.be.select(ui_name=self.report.el['select def_netbios_node_type'], ignore_hidden=True, axes="following-sibling").set(netbios_node_type_ui)
        
        self.step.genStep("Click the 'save' button")
        self.report.be.button(ui_name=self.report.el['button def_save']).click()
        assert_true(self.report.be.text(ui_name=self.report.el['text save_suc_message']).is_displayed())
        
        self.step.genStep("Verify the Rest data has been updated")
        rest_data = getGmsRestSession(GmsRestURL.DHCPCONFIG)
        self.step.genInfo("rest_data === %s" %rest_data)
        
        mode_rest = rest_data["mode"]
        assert_equal(mode_rest, mode_ui)
        
        dhcp_pool_subnet_rest = str(rest_data["serverConfig"]["blockStartIp"])+'/'+str(rest_data["serverConfig"]["blockMask"])
        assert_equal(dhcp_pool_subnet_rest, dhcp_pool_subnet_ui+'/'+mask_ui)
        
        subnet_mask_rest = rest_data["serverConfig"]["defaultSubnetMask"]
        assert_equal(subnet_mask_rest, subnet_mask_ui)
        
        start_offset_rest = rest_data["serverConfig"]["startOffset"]
        assert_equal(start_offset_rest, start_offset_ui)
        
        end_offset_rest = rest_data["serverConfig"]["endOffset"]
        assert_equal(end_offset_rest, end_offset_ui)
        
        default_lease_rest = rest_data["serverConfig"]["defaultLease"]
        default_lease_ui = default_lease_ui*60*60
        assert_equal(default_lease_rest, default_lease_ui)
        
        maximum_lease_rest = rest_data["serverConfig"]["maxLease"]
        maximum_lease_ui = maximum_lease_ui*60*60
        assert_equal(maximum_lease_rest, maximum_lease_ui)
        
        gateway_rest = rest_data["serverConfig"]["defaultGatewayEnabled"]
        assert_equal(gateway_rest, gateway_ui)
        
        dns_server_rest = rest_data["serverConfig"]["dnsServers"][0]
        assert_equal(dns_server_rest, dns_server_ui)
        
        ntp_server_rest = rest_data["serverConfig"]["ntpServers"][0]
        assert_equal(ntp_server_rest, ntp_server_ui)
        
        netbios_name_server_rest = rest_data["serverConfig"]["netBiosServers"][0]
        assert_equal(netbios_name_server_rest, netbios_name_server_ui)
        
        netbios_node_type_rest = rest_data["serverConfig"]["netBiosNodeType"]
        assert_equal(netbios_node_type_rest, netbios_node_type_ui)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
