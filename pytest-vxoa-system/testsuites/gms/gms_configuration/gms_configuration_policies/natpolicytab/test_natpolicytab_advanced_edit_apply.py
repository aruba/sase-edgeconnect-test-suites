import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_advanced_edit_apply
]
class TestNatPolicyAdvancedTabAdvancedEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Nat Policy advanced tab works well.
    author: llei
    """
    def init(self):
        self.report = NatpolicyTab(False)
        self.report.vel = dict(list(self.report.be.el['vxoa_conf_nat_policy'].items()) + list(self.report.be.el['vxoa_conf_policy'].items()))

    def before(self):
        self.report.be.button(ui_name=self.report.el['button def_advanced']).click()

    def config(self):
        self.report.be.text(ui_name=self.report.vel['text def_adv_set'], section=self.edit_section).click(10)
        self.report.be.button(ui_name=self.report.vel['button def_add_map'], section=self.edit_section).click(1)
        self.map_name = genRandomChar('alphabet', 8)
        self.report.be.inputbox(section=self.report.vel['text dlg_title_create_map']).set(self.map_name)
        self.report.be.button(ui_name=self.report.vel['button add']).click(1)
        self.report.be.button(ui_name=self.report.vel['button def_add_entry']).click()
        self.conf_settings = [self.app_name, 'map1 (active)', '65535', 'Match Everything', 'no-nat', 'none', 'auto', 'No', '']

    def verify(self):
        self.step.genStep("Verify the table data is correct")
        rest1 = applianceGet(self.report.rest, other_app='no')
        self.app1 = ApMgmGlobals.getAppliance()
        rest_config = [[self.app1['name'].upper(),rest1]]
        self.ap_rst = self.report.parseNeConfig(rest_config)
        self.ui_rep = self.report.tb.data(columns=self.columns,included=False)
        #self.ui_rep = self.report.tb.data(columns=self.report.be.dict_filter(self.report.el,'table edit').values(), included=False)
        self.step.genInfo('GMS UI report data: %s, Rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(self.ap_rst[0] in self.ui_rep)

    def restore(self):
        sp_sess = ApplianceSession(ApMgmGlobals().getAppliance())
        sp_sess.execute("no nat-map %s" % self.map_name)
        sp_sess.close()
        
    def test_NatPolicyAdvancedTabEditApply(self):
        self.gmsEditApplyTemp()
