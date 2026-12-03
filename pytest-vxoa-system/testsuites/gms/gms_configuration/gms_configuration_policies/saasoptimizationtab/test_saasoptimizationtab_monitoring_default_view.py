import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_saasoptimizationtab_monitoring_default_view
]

class TestSaasoptimizationTabMonitoringDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Saas-optimization -monitoring tab
    author: zzhou
    """
    def init(self):
        self.report = SaasoptimizationTab(False)
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}
    
    def before(self):
        self.step.genStep('Click on button "%s" to change to report "%s".' % (self.report.el['button def_monitor'], self.report.el['text title']))
        self.report.be.button(ui_name=self.report.el['button def_monitor']).click(1)
    
    def test_SaasoptimizationTabMonitoringDefaultView(self):
        self.reportDefaultViewTemp()
