import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.reachabilitytab,
    pytest.mark.test_reachabilitytab_a2g_default_view,
    pytest.mark.sanity_test
]
class TestReachabilitytabAppliancetoGMSsDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Reachability 'Appliance to GMSs' Report
    author: rwei
    """
    def init(self):
        self.report = ReachabilityTab(False)
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}
    
    def before(self):
        self.step.genStep('Click on button "%s" to change view.' % self.report.el['button def_app2gms'])
        self.report.be.button(ui_name=self.report.el['button def_app2gms']).click(1)
        self.step.genStep("Verify '%s' view is selected." % self.report.el['button def_app2gms'])
        assert_true(self.report.be.el['common_element']['icon active_status'] in self.report.be.button(ui_name=self.report.el['button def_app2gms']).loc.get_attribute('class'))
        
    def test_ReachabilitytabAppliancetoGMSsDefaultView(self):
        self.reportDefaultViewTemp()
