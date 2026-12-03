import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_dhcp_settings_default_values
]
class TestDeploymentProfilesDhcpSettingsDefaultValues(unittest.TestCase):
    """
    sel-995:Verify the default values for DHCP settings for a deployment profile
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dp = DeploymentProfiles()
        self.report = ConfDhcpServer(True)
        self.menu = Menu()
        
    def test_deploymentProfilesDhcpSettingsDefaultValues(self):
        self.step.genStep("Post a new data from DHCP Server")
        
        subnet_mask_rest = random.randint(0,32)
        start_offset_rest  = random.randint(0,100)
        end_offset_rest  = random.randint(0,100)
        default_lease_rest = random.randint(0,100)
        maximum_lease_rest = random.randint(0,100)
        ran_list =[True,False]
        gateway_rest = random.choice(ran_list)
        dns_ip_list = genIpAddr(3)
        dns_server_rest = dns_ip_list[0]+','+dns_ip_list[1]+','+dns_ip_list[2]
        ntp_ip_list = genIpAddr(3)
        ntp_server_rest = ntp_ip_list[0]+','+ntp_ip_list[1]+','+ntp_ip_list[2]
        netbios_ip_list = genIpAddr(3)
        netbios_name_server_rest = netbios_ip_list[0]+','+netbios_ip_list[1]+','+netbios_ip_list[2]
        netbios_node_type_rest = "B"
        ip_list = genIpAddr(1)
        destination_dhcp_server_rest = ip_list[0]
        opt82_rest = random.choice(ran_list)
        opt82Policy_rest = "append"
        
        def_data ={
                  "mode": "server",
                  "serverConfig": {
                    "blockStartIp": (lab_credentials.get('ip_3061')),
                    "blockMask": 20,
                    "numOfIps": 0,
                    "defaultSubnetMask": subnet_mask_rest,
                    "startIp": "",
                    "endIp": "",
                    "startOffset": start_offset_rest,
                    "endOffset": end_offset_rest,
                    "defaultLease": default_lease_rest*60*60,
                    "maxLease": maximum_lease_rest*60*60,
                    "defaultGateway": "true",
                    "defaultGatewayEnabled": gateway_rest,
                    "dnsServers": [
                      dns_server_rest
                    ],
                    "ntpServers": [
                      ntp_server_rest
                    ],
                    "netBiosServers": [
                      netbios_name_server_rest
                    ],
                    "netBiosNodeType": netbios_node_type_rest,
                    "staticIps": [],
                    "reservations": [],
                    "localReservations": [],
                    "applianceReservations": []
                  },
                  "relayConfig": {
                    "destDhcpServer": destination_dhcp_server_rest,
                    "opt82": opt82_rest,
                    "opt82Policy": opt82Policy_rest
                  }
                }
        postGmsRestSession(GmsRestURL.DHCPCONFIG,def_data)
        
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Go to Deployment Profiles, and add a deployment profile %s" % name1)
        self.menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        self.dp.addProfile(name1)
        
        self.step.genStep("Go to DHCP Settings")
        self.dp.be.icon(attr=self.dp.el["icon dhcp_server_icon"],ignore_hidden=True).click(1)
        
        self.step.genStep("Get UI data")
        dlg_container = self.dp.el['text ds_dhcp_settings']
        subnet_mask_ui = self.dp.be.inputbox(ui_name=self.dp.el['inputbox ds_subnet_mask'], axes="following-sibling",ignore_hidden=True, section=dlg_container).value
        start_offset_ui = self.dp.be.inputbox(ui_name=self.dp.el['inputbox ds_start_offset'], axes="following-sibling",ignore_hidden=True, section=dlg_container).value
        end_offset_ui = self.dp.be.inputbox(ui_name=self.dp.el['inputbox ds_end_offset'], axes="following-sibling",ignore_hidden=True, section=dlg_container).value
        default_lease_ui = self.dp.be.inputbox(ui_name=self.dp.el['inputbox ds_default_lease'], axes="following-sibling",ignore_hidden=True, section=dlg_container).value
        maximum_lease_ui = self.dp.be.inputbox(ui_name=self.dp.el['inputbox ds_maximum_lease'], axes="following-sibling",ignore_hidden=True, section=dlg_container).value
        gateway_ui = self.dp.be.checkbox(ui_name=self.dp.el['checkbox ds_default_gateway'], ignore_hidden=True, axes="following-sibling").value
        dns_server_ui = self.dp.be.textarea(ui_name=self.dp.el['textarea ds_dns_server'], axes="following-sibling",ignore_hidden=True, section=dlg_container).value
        ntp_server_ui = self.dp.be.textarea(ui_name=self.dp.el['textarea ds_ntp_server'], axes="following-sibling",ignore_hidden=True, section=dlg_container).value
        netbios_name_server_ui = self.dp.be.textarea(ui_name=self.dp.el['textarea ds_netbios_name_server'], axes="following-sibling",ignore_hidden=True, section=dlg_container).value    
        netbios_node_type_ui = self.dp.be.select(ui_name=self.dp.el['select ds_netbios_node_type'], ignore_hidden=True, axes="following-sibling").value
        destination_dhcp_server_ui = self.dp.be.textarea(ui_name=self.dp.el['textarea ds_destination_dhcp_server'],ignore_hidden=True, section=dlg_container).value
        opt82_ui = self.dp.be.checkbox(ui_name=self.dp.el['checkbox ds_enable_option_82'], section=dlg_container).value
        opt82Policy_ui = self.dp.be.select(ui_name=self.dp.el['select ds_option_82_policy'], ignore_hidden=True, section=dlg_container).value
        
        self.step.genStep("Verify the UI data equals to Rest data")
        assert_equal(subnet_mask_ui.strip(), str(subnet_mask_rest))
        assert_equal(start_offset_ui.strip(), str(start_offset_rest))
        assert_equal(end_offset_ui.strip(), str(end_offset_rest))
        assert_equal(default_lease_ui.strip(), str(default_lease_rest))
        assert_equal(maximum_lease_ui.strip(), str(maximum_lease_rest))
        assert_equal(str(gateway_ui).strip(), str(gateway_rest).strip())
        assert_equal(dns_server_ui.strip(), dns_server_rest)
        assert_equal(ntp_server_ui.strip(), ntp_server_rest)
        assert_equal(netbios_name_server_ui.strip(), netbios_name_server_rest)
        assert_equal(str(netbios_node_type_ui).strip(), str(netbios_node_type_rest).strip())
        
        assert_equal(destination_dhcp_server_ui.strip(), destination_dhcp_server_rest)
        assert_equal(str(opt82_ui).strip(), str(opt82_rest).strip())
        assert_equal(opt82Policy_ui.strip(), opt82Policy_rest)
        
        self.dp.be.button(ui_name=self.dp.el["button close"], section=dlg_container).click()
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
