import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_basic_edit_apply
]
class TestNatPolicyTabBasicEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Nat Policy Basic tab works well.
    author: llei
    """
    def init(self):
        self.report = NatpolicyTab()
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_nat_policy'].items()) + list(self.report.be.el['vxoa_conf_policy'].items()))

    def config(self):
        time.sleep(30)
        self.report.be.icon(attr=self.report.vel['icon adv_btn'], section=self.edit_section).click(10)
        self.report.be.button(ui_name=self.report.vel['button def_add_map'], section=self.edit_section).click(1)
        self.map_name = genRandomChar('alphabet', 8)
        self.report.be.inputbox(section=self.report.vel['text dlg_title_create_map']).set(self.map_name)
        self.report.be.button(ui_name=self.report.vel['button add']).click(1)
        self.report.be.button(ui_name=self.report.vel['button def_add_entry']).click()
        self.conf_settings = [self.app_name, 'No', 'auto', 'No', 'No', 'auto', 'No']

    def restore(self):
        sp_sess = ApplianceSession(ApMgmGlobals().getAppliance())
        sp_sess.execute("no nat-map %s" % self.map_name)
        sp_sess.close()
        
    def test_NatPolicyTabBasicEditApply(self):
        self.gmsEditApplyTemp()
