import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.dhcp_server,
    pytest.mark.test_dhcp_server_con_validation
]
class TestDhcpServerConValidation(unittest.TestCase):
    """
    Verify validation for page "Dhcp Server Configuration Report"
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.gms_menu = Menu()
        self.report = ConfDhcpServer(True)
       
    def test_dhcpServerConValidation(self):
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.step.genStep("Delete all of the data")
        def_data ={
              "mode": "",
              "serverConfig": {
                "blockStartIp": "",
                "blockMask": "",
                "defaultSubnetMask": "",
                "startIp": "",
                "endIp": "",
                "startOffset": 0,
                "endOffset": 0,
                "defaultLease": 0,
                "maxLease": 0,
                "defaultGateway": "",
                "defaultGatewayEnabled": False,
                "dnsServers": [
                  ""
                ],
                "ntpServers": [
                  ""
                ],
                "netBiosServers": [
                  ""
                ],
                "netBiosNodeType": "",
                "reservations": [
                  {
                    "startIp": "",
                    "mask": 0,
                    "neId": "",
                    "ifName": ""
                  }
                ],
                "localReservations": [
                  {
                    "startIp": "",
                    "mask": 0,
                    "neId": "",
                    "ifName": ""
                  }
                ],
                "applianceReservations": [
                  {
                    "startIp": "",
                    "mask": 0,
                    "neId": "",
                    "ifName": ""
                  }
                ]
              },
              "relayConfig": {
                "destDhcpServer": "",
                "opt82": False,
                "opt82Policy": ""
              }
            }
        postGmsRestSession(GmsRestURL.DHCPCONFIG,def_data)
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click(3)
        
        dhcp_section = self.report.be.icon(attr=self.report.el['icon dhcp_server_container']).xpath
        self.step.genStep("Verify select 'No DHCP', or 'DHCP Server' or 'DHCP relay'")
        invalid_list = random.randint(0,32)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_subnet_mask'], axes="following-sibling",ignore_hidden=True, section=dhcp_section).set(invalid_list)
        self.report.be.button(ui_name=self.report.el['button def_save']).click()
        msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'])
        assert_true(msg_bar.is_displayed()) 
        assert_true(self.report.el['text invalid_select_dhcp'] in msg_bar.text)
        
        self.step.genStep("Post a new data for DHCP Server")
        def_data ={
                  "mode": "server",
                  "serverConfig": {
                    "blockStartIp": (lab_credentials.get('ip_3061')),
                    "blockMask": 24,
                    "numOfIps": 0,
                    "defaultSubnetMask": 12,
                    "startIp": "",
                    "endIp": "",
                    "startOffset": 10,
                    "endOffset": 15,
                    "defaultLease": 36000,
                    "maxLease": 72000,
                    "defaultGateway": "",
                    "defaultGatewayEnabled": False,
                    "dnsServers": [
                      (lab_credentials.get('ip_3062'))
                    ],
                    "ntpServers": [
                      (lab_credentials.get('ip_3063'))
                    ],
                    "netBiosServers": [
                      (lab_credentials.get('ip_3064'))
                    ],
                    "netBiosNodeType": "B",
                    "staticIps": [],
                    "reservations": [],
                    "localReservations": [],
                    "applianceReservations": []
                  },
                  "relayConfig": {
                    "destDhcpServer": (lab_credentials.get('ip_3065')),
                    "opt82": False,
                    "opt82Policy": "append"
                  }
                }
        postGmsRestSession(GmsRestURL.DHCPCONFIG,def_data)
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click(3)
        
        
        for key,val in list(self.report.be.dict_filter(self.report.el,'textarea').items()):
            ip_list = genIpAddr(3)
            ip_invalid_1 = ip_list[0]+' '+ip_list[1]+' '+ip_list[2]
            ip_invalid_2 = ip_list[0]+'\n'+ip_list[1]+'\n'+ip_list[2]
            invalid_list = [genRandomChar(str_type = "alphabet",length=10),genRandomChar(str_type = "spec_char",length=10),ip_invalid_1,ip_invalid_2,'\ue003']
            for i in range(0,len(invalid_list)):
                self.step.genStep("Verify the invalid values for '%s'." % val)
                self.report.be.auto_detect(element_type=key, ui_name=val, axes="following-sibling",ignore_hidden=True, section=dhcp_section).set(invalid_list[i])
                self.report.be.button(ui_name=self.report.el['button def_save']).click()
                msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'])
                assert_true(msg_bar.is_displayed())
                assert_true(self.report.el['text invalid_message'] in msg_bar.text)
                ip_list = genIpAddr(1)
                ip_ui = ip_list[0]
                self.report.be.auto_detect(element_type=key, ui_name=val, axes="following-sibling",ignore_hidden=True, section=dhcp_section).set(ip_ui)
                self.report.be.icon(attr=self.report.el["icon close"],ignore_hidden=True).click()
                
        for key,val in list(self.report.be.dict_filter(self.report.el,'inputbox').items()):
            if self.report.el['textarea def_destination_dhcp_server']==val: 
                self.step.genStep("Select DHCP Relay")
                self.report.be.radiobutton(ui_name=self.report.el['radiobutton dhcp_relay'],ignore_hidden=True, section=dhcp_section).click(1)
            else:
                self.step.genStep("Select DHCP Server")
                self.report.be.radiobutton(ui_name=self.report.el['radiobutton dhcp_server'],ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_icon']).xpath).click(1)
    
            if self.report.el['inputbox def_subnet_mask']==val: 
                invalid_list = [genRandomChar(str_type = "alphabet",length=10),genRandomChar(str_type = "spec_char",length=10),random.randint(33,100),'\ue003']
            else:
                invalid_list = [genRandomChar(str_type = "alphabet",length=10),genRandomChar(str_type = "spec_char",length=10),'\ue003']
                
            old_value = self.report.be.auto_detect(element_type=key, ui_name=val, axes="following-sibling",ignore_hidden=True, section=dhcp_section).value  
            for i in range(0,len(invalid_list)):
                self.step.genStep("Verify the invalid values for '%s'." % val)
                self.report.be.auto_detect(element_type=key, ui_name=val, axes="following-sibling",ignore_hidden=True, section=dhcp_section).set(invalid_list[i])
                self.report.be.button(ui_name=self.report.el['button def_save']).click()
                msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'])
                assert_true(msg_bar.is_displayed()) 
                assert_true(self.report.el['text invalid_message'] in msg_bar.text)
                self.report.be.auto_detect(element_type=key, ui_name=val, axes="following-sibling",ignore_hidden=True, section=dhcp_section).set(old_value)
                self.report.be.icon(attr=self.report.el["icon close"],ignore_hidden=True).click()
                
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
