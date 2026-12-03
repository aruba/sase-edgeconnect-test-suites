import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.routepolicytab,
    pytest.mark.test_routepolicytab_edit_apply
]
class TestRoutePolicyTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Route Policy tab works well.
    author: llei
    """
    def init(self):
        self.report = RoutePolicyTab()
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_route_policy'].items()) + list(self.report.be.el['vxoa_conf_policy'].items()))

    def before(self):
        self.report.be.checkbox(ui_name=self.report.el['checkbox display_active_policies']).set(False)

    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add_map'], section=self.edit_section).click(1)
        self.map_name = genRandomChar('alphabet', 8)
        self.report.be.inputbox(section=self.report.vel['text dlg_title_create_map']).set(self.map_name)
        self.report.be.button(ui_name=self.report.vel['button add']).click(1)
        self.report.be.button(ui_name=self.report.vel['button add_rule']).click()
        self.conf_settings = [self.app_name, self.map_name, '65535', 'Protocol ip', 'auto optimized', 'default', 'pass-through', '']

    def restore(self):
        sp_sess = ApplianceSession(ApMgmGlobals().getAppliance())
        sp_sess.execute("no route-map %s" % self.map_name)
        sp_sess.close()
        
    def test_RoutePolicyTabEditApply(self):
        self.gmsEditApplyTemp()
