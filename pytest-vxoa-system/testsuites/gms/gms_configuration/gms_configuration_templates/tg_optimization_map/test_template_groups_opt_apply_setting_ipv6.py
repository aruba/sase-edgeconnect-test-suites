import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_optimization_map,
    pytest.mark.test_TemplateGroupsOptApplySettingIpv6
]
class TestTemplateGroupsOptPolicyApplySettingIpv6(TGApplySettingTemp,unittest.TestCase):
    """
    Verify Template and Reports in GMS using IPv6 data -- Templates - Optimization Policy.
    author: bdong
    """
    def init(self):
        self.report = OptimizationTab()
        self.template_name = self.tg.el['link tn_opt_policies']
    
    def config(self):
        self.tgel = self.tg.be.el['gms_templates_opt_policies']
        self.tg.be.radiobutton(ui_name=self.tgel['radiobutton replace'], axes='preceding-sibling', ignore_hidden=True).set(True)
        self.tg.be.button(ui_name=self.tgel['button add_rule'], ignore_hidden=True).click()
        self.tg.tb.set(value={self.tgel['table match_criteria']:('Source IP/Subnet ' + lab_credentials.get('ip6_0084') + '/64')})
    
    def restore(self):
        self.tg.tb.delete()
    
    def getTempRest(self):
        self.tg_rst1 = [x for x in self.tg.parseOptRest(self.rest1)["map1"] if x[0] == '1000']
        self.tg_rst2 = [x for x in self.tg.parseOptRest(self.rest2)["map1"] if x[0] == '1000']
        
    def getUIReport(self):
        self.ui_rep = self.report.tb.data(columns=[self.report.el['table tcp_detail'], self.report.el['table edit']], included=False)
        
    def getTempUI(self):
        self.temp_ui = self.tg.tb.data(columns=['', self.tgel['table tcp_accel_details']], included=False)
        
    def test_TemplateGroupsOptApplySettingIpv6(self):
        self.tgApplySettingTemp()
