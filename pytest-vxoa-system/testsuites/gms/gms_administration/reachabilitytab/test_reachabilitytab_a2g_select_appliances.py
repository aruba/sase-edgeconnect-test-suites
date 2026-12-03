import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.reachabilitytab,
    pytest.mark.test_reachabilitytab_a2g_select_appliances
]
class TestReachabilitytabAppliancetoGMSsSelect(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify Reachability 'Appliance to GMSs' Report is displayed correctly when selecting different appliances.
    author: rwei
    """
    def init(self):
        self.report = ReachabilityTab(False)
        
    def before(self):
        self.step.genStep('Click on button "%s" to change view.' % self.report.el['button def_app2gms'])
        self.report.be.button(ui_name=self.report.el['button def_app2gms']).click(1)
        
    def test_ReachabilitytabAppliancetoGMSsSelect(self):
        self.reportSelAppliancesTemp()
