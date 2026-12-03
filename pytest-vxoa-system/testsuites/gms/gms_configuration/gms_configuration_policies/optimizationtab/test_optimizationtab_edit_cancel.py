import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_optimizationtab_edit_cancel
]
class TestOptimizationTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in Optimization Policy tab works well.
    author: yizhang
    """
    def init(self):
        self.report = OptimizationTab()
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_opt'].items()) + list(self.report.be.el['vxoa_conf_policy'].items()))
    
    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add_map'], section=self.edit_section).click(1)
        self.report.be.inputbox(section=self.report.vel['text dlg_title_create_map']).set(genRandomChar('alphabet', 8))
        self.report.be.button(ui_name=self.report.vel['button add']).click(1)
        self.report.be.button(ui_name=self.report.vel['button add_rule']).click()
    
    def getSettings(self):
        settings = []
        self.report.vtb = self.report.tb(table=self.edit_section)
        settings.append(self.report.be.select(section=self.edit_section).value)
        settings.append(self.report.be.checkbox(section=self.edit_section).value)
        settings.append(self.report.vtb.data())
        return settings
        
    def test_OptimizationTabEditCancel(self):
        self.gmsEditCancelTemp()
