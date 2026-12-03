import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_optimizationtab_edit_apply
]
class TestOptimizationPolicyTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Optimization Policy tab works well.
    author: llei
    """
    def init(self):
        self.report = OptimizationTab()
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_opt'].items()) + list(self.report.be.el['vxoa_conf_policy'].items()))

    def before(self):
        self.columns= [self.report.el['table edit'],self.report.el['table tcp_detail']]
        self.report.be.checkbox(ui_name=self.report.el['checkbox display_active_policies']).set(False)

    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add_map'], section=self.edit_section).click(1)
        self.map_name = genRandomChar('alphabet', 8)
        self.report.be.inputbox(section=self.report.vel['text dlg_title_create_map']).set(self.map_name)
        self.report.be.button(ui_name=self.report.vel['button add']).click(1)
        self.report.be.button(ui_name=self.report.vel['button def_add_entry']).click()
        self.conf_settings = [self.app_name, self.map_name, '65535', 'Match Everything', 'balanced', 'Yes', 'Yes', 'Yes','none','']

    def restore(self):
        sp_sess = ApplianceSession(ApMgmGlobals().getAppliance())
        sp_sess.execute("no opt-map %s" % self.map_name)
        sp_sess.close()
        
    def test_optimizationPolicyTabEditApply(self):
        self.gmsEditApplyTemp()
