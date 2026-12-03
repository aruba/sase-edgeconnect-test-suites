import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_dhcp_settings_validation
]
class TestDeploymentProfilesDhcpSettingsValidation(unittest.TestCase):
    """
    sel-994:Verify validation for every entry in the 'DHCP-Settings'
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dp = DeploymentProfiles()
        self.menu = Menu()
        
    def test_deploymentProfilesDhcpSettingsValidation(self):
        self.step.genStep("Post a new data from DHCP Server")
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
        
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Go to Deployment Profiles, and add a deployment profile %s" % name1)
        self.menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        self.dp.addProfile(name1)
        
        self.step.genStep("Go to DHCP Settings")
        self.dp.be.icon(attr=self.dp.el["icon dhcp_server_icon"],ignore_hidden=True).click(1)
        dlg_container = self.dp.el['text ds_dhcp_settings']
        
        
        for key,val in list(self.dp.be.dict_filter(self.dp.el,'textarea ds_').items()):
            ip_list = genIpAddr(3)
            ip_invalid_1 = ip_list[0]+' '+ip_list[1]+' '+ip_list[2]
            ip_invalid_2 = ip_list[0]+'\n'+ip_list[1]+'\n'+ip_list[2]
            invalid_list = [genRandomChar(str_type = "alphabet",length=10),genRandomChar(str_type = "spec_char",length=10),ip_invalid_1,ip_invalid_2]
            for i in range(0,len(invalid_list)):
                self.step.genStep("Verify the invalid values for '%s'." % val)
                self.dp.be.auto_detect(element_type=key, ui_name=val, axes="following-sibling",ignore_hidden=True, section=dlg_container).set(invalid_list[i])
                msg_bar = self.dp.be.icon(attr=self.dp.be.el['common_element']['icon global_msg'])
                assert_true(msg_bar.is_displayed())
                assert_true(self.dp.el['text invalid_textarea_message'] in msg_bar.text)
                ip_list = genIpAddr(1)
                ip_ui = ip_list[0]
                self.dp.be.icon(attr=self.dp.el["icon close"],ignore_hidden=True, section=msg_bar.xpath).click()
                self.dp.be.auto_detect(element_type=key, ui_name=val, axes="following-sibling",ignore_hidden=True, section=dlg_container).set(ip_ui)
                
        for key,val in list(self.dp.be.dict_filter(self.dp.el,'inputbox ds_').items()):
            if self.dp.el['textarea ds_destination_dhcp_server']==val: 
                self.step.genStep("Select DHCP Relay")
                self.dp.be.radiobutton(ui_name=self.dp.el['radiobutton ds_dhcp_relay'],ignore_hidden=True, section=dlg_container).click(1)
            else:
                self.step.genStep("Select DHCP Server")
                self.dp.be.radiobutton(ui_name=self.dp.el['radiobutton ds_dhcp_server'],ignore_hidden=True, section=dlg_container).click(1)
    
            if self.dp.el['inputbox ds_subnet_mask']==val: 
                invalid_list = [genRandomChar(str_type = "alphabet",length=10),genRandomChar(str_type = "spec_char",length=10),random.randint(33,100)]
            else:
                invalid_list = [genRandomChar(str_type = "alphabet",length=10),genRandomChar(str_type = "spec_char",length=10)]
            
            old_value = self.dp.be.auto_detect(element_type=key, ui_name=val, axes="following-sibling",ignore_hidden=True, section=dlg_container).value
                
            for i in range(0,len(invalid_list)):
                self.step.genStep("Verify the invalid values for '%s'." % val)
                self.dp.be.auto_detect(element_type=key, ui_name=val, axes="following-sibling",ignore_hidden=True, section=dlg_container).set(invalid_list[i])
                msg_bar = self.dp.be.icon(attr=self.dp.be.el['common_element']['icon global_msg'])
                assert_true(msg_bar.is_displayed())
                if self.dp.el['inputbox ds_subnet_mask']==val: 
                    assert_true(self.dp.el['text invalid_mask'] in msg_bar.text)
                elif self.dp.el['textarea ds_destination_dhcp_server']==val: 
                    assert_true(self.dp.el['text invalid_textarea_message'] in msg_bar.text)
                else:
                    assert_true(self.dp.el['text invalid_inputbox_message'] in msg_bar.text)
                self.dp.be.icon(attr=self.dp.el["icon close"],ignore_hidden=True, section=msg_bar.xpath).click()
                self.dp.be.auto_detect(element_type=key, ui_name=val, axes="following-sibling",ignore_hidden=True, section=dlg_container).set(old_value)
        
        self.dp.be.button(ui_name=self.dp.el["button close"], section=dlg_container).click()
           
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
