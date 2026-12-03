import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.bandwidthcostsavings,
    pytest.mark.test_bandwidthcostsavings_default_view,
    pytest.mark.sanity_test
]
class TestBandwidthcostsavingsDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify bandwidth cost savings tab default view
    author: zzhou
    """
    def init(self):  
        self.report = BandwidthCostSavings()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}

    def before(self):
        self.help_link =True
        if self.report.be.text(ui_name = self.report.el['text cost_con']).is_displayed():
            self.report.be.button(ui_name = self.report.el['button close'], section = self.report.el['text cost_con']).click()
        self.el_section=self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        
        assert_equal(self.drive_data['gradu'],self.report.be.select(ui_name=self.report.el['select def_granularity'],section = self.el_section).options)
        
    def verifyTable(self):
        self.step.genStep("Verify table header is correct.")
        exp_hdr = list(self.report.be.dict_filter(self.report.el, ['table ab_']).values())
        act_hdr = [x for x in self.report.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
    
    def after(self):    
        self.report.be.button(ui_name=self.report.el['button def_configure'],section=self.el_section).click(1)
        
        self.cost_section = self.report.be.icon(attr=self.report.el['icon cost'],ignore_hidden=True).xpath
        assert_true(self.report.be.button(ui_name=self.report.el['button add_data'],section=self.cost_section).is_displayed())

        assert_true(self.report.be.text(ui_name=self.report.el['text cost_con'],section=self.cost_section).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button save'],section=self.cost_section).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button cancel'],section=self.cost_section).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button close'],section=self.cost_section).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button close'],section=self.cost_section).is_enabled())
        
        self.step.genStep("Verify the {0} table header is correct.".format(self.report.el['text cost_con']))
        exp2_hdr = list(self.report.be.dict_filter(self.report.el, ['table co_']).values())
        act2_hdr = [x for x in self.report.tb2.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp2_hdr,act2_hdr))
        assert_equal(sorted(exp2_hdr),sorted(act2_hdr))
        
        self.report.be.button(ui_name=self.report.el['button close'],section=self.cost_section).click(1)
        
    def test_BandwidthCostSavingsDefaultView(self):
        self.reportDefaultViewTemp()
