import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_saasoptimizationtab_edit_cancel
]
class TestSaasoptimizationTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in SaaS Optimization tab works well.
    author: yizhang
    """
    def init(self):
        self.report = SaasoptimizationTab()
        self.report.vel = self.report.be.el['vxoa_conf_saasopt']
    
    def config(self):
        self.report.be.checkbox(ui_name=self.report.vel['checkbox def_enable_saas_opt'], section=self.edit_section).set(random.choice([True, False]))
        self.report.be.inputbox(ui_name=self.report.vel['inputbox def_rtt_calc_int'], section=self.edit_section).set(random.randint(1,1440))
    
    def getSettings(self):
        settings = []
        settings.append(self.report.be.checkbox(ui_name=self.report.vel['checkbox def_enable_saas_opt'], section=self.edit_section).value)
        settings.append(self.report.be.inputbox(ui_name=self.report.vel['inputbox def_rtt_calc_int'], section=self.edit_section).value)
        return settings
        
    def test_SaasoptimizationTabEditCancel(self):
        self.gmsEditCancelTemp()
