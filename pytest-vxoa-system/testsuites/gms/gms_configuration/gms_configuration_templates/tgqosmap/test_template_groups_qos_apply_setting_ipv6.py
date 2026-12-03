import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgqosmap,
    pytest.mark.test_template_groups_qos_apply_setting_ipv6
]
class TestTemplateGroupsQosPolicyApplySettingIpv6(TGApplySettingTemp,unittest.TestCase):
    """
    Verify Template and Reports in GMS using IPv6 data -- QoS
    author: tzhao
    """
    def init(self):
        self.report = QosTab()
        self.template_name = self.tg.el['link tn_qos_policies']
    
    def config(self):
        self.tgel = self.tg.be.el['gms_templates_qos_policies']
        self.tg.be.radiobutton(ui_name=self.tgel['radiobutton replace'], axes='preceding-sibling', ignore_hidden=True).set(True)
        self.tg.be.button(ui_name=self.tgel['button add_rule'], ignore_hidden=True).click()
        self.tg.tb.set(value={self.tgel['table match_criteria']:('Source IP/Subnet ' + lab_credentials.get('ip6_0084') + '/64,  Dest IP/Subnet ' + lab_credentials.get('ip6_0171') + '/64')})
    
    def restore(self):
        self.tg.tb.delete()
    
    def getTempRest(self):
        self.tg_rst1 = [x for x in self.tg.parseQosRest(self.rest1)["map1"] if x[0] == '1000']
        self.tg_rst2 = [x for x in self.tg.parseQosRest(self.rest2)["map1"] if x[0] == '1000']

    def getUIReport(self):
        self.ui_rep = self.report.tb.data(columns=self.report.el['table edit'], included=False)
    
    def test_TemplateGroupsQosPolicyApplySettingIpv6(self):
        self.tgApplySettingTemp()
        
