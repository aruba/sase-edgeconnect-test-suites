import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.reachabilitytab,
    pytest.mark.test_reachabilitytab_g2a_default_view,
    pytest.mark.sanity_test
]
class TestReachabilitytabGMStoAppliancesDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Reachability 'GMS to Appliances' Report
    author: rwei
    """
    def init(self):
        self.report = ReachabilityTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}
    
    def before(self):
        self.step.genStep("Verify '%s' view is selected." % self.report.el['button def_gms2app'])
        assert_true(self.report.be.el['common_element']['icon active_status'] in self.report.be.button(ui_name=self.report.el['button def_gms2app']).loc.get_attribute('class'))
        
    def test_ReachabilitytabGMStoAppliancesDefaultView(self):
        self.reportDefaultViewTemp()
