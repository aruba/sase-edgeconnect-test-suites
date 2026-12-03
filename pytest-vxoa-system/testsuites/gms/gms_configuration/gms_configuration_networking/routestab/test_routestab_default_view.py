import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.routestab,
    pytest.mark.test_routestab_default_view,
    pytest.mark.sanity_test
]
class TestRoutesTabDefaultView(ReportDefaultViewTemp, unittest.TestCase):
    """
    sel-1308:Verify the default view of "Routes" is correct
    author: yizhang
    """
    def init(self):
        self.report = RoutesTab()
        self.help_link = True
        self.exp_btn_status = {self.report.el['button def_apply']:False,self.report.el['button def_cancel']:False,self.report.el['button def_add']:True,self.report.el['button def_refresh']:True}
    
    def before(self):
        self.step.genStep("Verify text '%s' is displayed." % self.report.el['text select_app'])
        assert_true(self.report.be.text(ui_name=self.report.el['text select_app']).is_displayed())
        sp = ApMgmGlobals.getAppliance()
        self.step.genStep("Select appliance %s." % sp['name'].upper())
        self.tree.select("%s (%s)" % (sp['mgmt_addr'], sp['name'].upper()))
        self.report.waitWaitingDialogInvisiable()
        self.step.genStep("Verify table titles are displayed.")
        for t in [self.report.el['text mgmt'], self.report.el['text wan'], self.report.el['text lan']]:
            assert_true(self.report.be.text(ui_name=t, section=self.report.be.icon(attr=self.report.el['icon main_sec']).loc).is_displayed())
        self.step.genStep("Verify the button %s in LAN section is displayed and enabled." % self.report.el['button def_add'])
        add_btn = self.report.be.button(ui_name=self.report.el['button def_add'], section=self.report.el['text lan'])
        assert_true(add_btn.is_displayed())
        assert_true(add_btn.is_enabled())
        self.step.genStep("Verify inputboxes Search in Management, WAN, LAN sections are displayed.")
        assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox search'], section=self.report.el['text mgmt']).is_displayed())
        assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox search'], section=self.report.el['text wan']).is_displayed())
        assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox search'], section=self.report.el['text lan']).is_displayed())
    
    def verifyTable(self):
        exp_hdrs = list(self.report.be.dict_filter(self.report.el, ['table mgmt']).values())
        act_hdrs = [_f for _f in self.report.tb_mgmt.header if _f]
        self.step.genStep("Verify table %s hearders are %s" % (self.report.el['text mgmt'], exp_hdrs))
        assert_equal(sorted(act_hdrs), sorted(exp_hdrs))
        
        exp_hdrs = list(self.report.be.dict_filter(self.report.el, ['table wan']).values())
        act_hdrs = [_f for _f in self.report.tb_wan.header if _f]
        self.step.genStep("Verify table %s hearders are %s" % (self.report.el['text wan'], exp_hdrs))
        assert_equal(sorted(act_hdrs), sorted(exp_hdrs))
        
        exp_hdrs = list(self.report.be.dict_filter(self.report.el, ['table lan']).values())
        act_hdrs = [_f for _f in self.report.tb_lan.header if _f]
        self.step.genStep("Verify table %s hearders are %s" % (self.report.el['text lan'], exp_hdrs))
        assert_equal(sorted(act_hdrs), sorted(exp_hdrs))
    
    def test_RoutesTabDefaultView(self):
        self.reportDefaultViewTemp()
