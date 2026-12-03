import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_user_defined_apps,
    pytest.mark.TestTemplateGroupsUDAApplySettingIpv6
]
class TestTemplateGroupsUDAApplySettingIpv6(TGApplySettingTemp,unittest.TestCase):
    """
    Verify Template and Reports in GMS using IPv6 data -- UDA
    author: yizhang
    """
    def init(self):
        self.report = UDATab()
        self.template_name = self.tg.el['link tn_uda']
    
    def config(self):
        self.tgel = self.tg.be.el['gms_templates_uda']
        self.tg.be.radiobutton(ui_name=self.tgel['radiobutton replace'], axes='preceding-sibling', ignore_hidden=True).set(True)
        self.tg.be.button(ui_name=self.tgel['button add_rule']).click()
        self.tg.tb.set(value={self.tgel['table source_ip']: (lab_credentials.get('ip6_0171') + '/64'), self.tgel['table dest_ip']: (lab_credentials.get('ip6_0182') + '/64')})
    
    def restore(self):
        self.tg.tb.delete()
    
    def getTempUI(self):
        self.temp_ui = self.tg.tb.data(columns='', included=False)
        list(map(lambda x: x.insert(5,'0'), self.temp_ui))
    
    def getTempRest(self):
        self.tg_rst1 = self.report.parseRest(self.rest1)
        self.tg_rst2 = self.report.parseRest(self.rest2)
        
    def getUIReport(self):
        self.ui_rep = self.report.tb.data(columns=self.report.el['table edit'], included=False)
    
    def test_TemplateGroupsUDAApplySettingIpv6(self):
        self.tgApplySettingTemp()
