import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgacls,
    pytest.mark.test_template_groups_acls_apply_setting_ipv6
]
class TestTemplateGroupsAclsApplySettingIpv6(TGApplySettingTemp,unittest.TestCase):
    """
    Verify Template and Reports in GMS using IPv6 data
    author: rwei
    """
    def init(self):
        self.report = ACLSTab()
        self.template_name = self.tg.el['link tn_acls']
    
    def config(self):
        self.tgel = self.tg.be.el['gms_template_acls']
        self.tg.be.radiobutton(ui_name=self.tgel['radiobutton replace'], axes='preceding-sibling', ignore_hidden=True).set(True)
        self.tg.be.button(ui_name=self.tgel['button add_rule'], ignore_hidden=True).click()
        self.tg.tb.set(value={self.tgel['table hdr_match_criteria']:('Source IP/Subnet ' + lab_credentials.get('ip6_0084') + '/64,  Dest IP/Subnet ' + lab_credentials.get('ip6_0171') + '/64')})
    
    def restore(self):
        self.tg.tb.delete()
    
    def getTempRest(self):
        self.tg_rst1 = self.tg.parseAclsRest(self.rest1)["NewACL"]
        self.tg_rst2 = self.tg.parseAclsRest(self.rest2)["NewACL"]
        
    def test_TemplateGroupsAclsApplySettingIpv6(self):
        self.tgApplySettingTemp()
