import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.qospolicytab,
    pytest.mark.test_qospolicytab_refresh
]
class TestQosPolicyTabRefresh(ReportRefreshTemp,unittest.TestCase):
    """
    Verify the function of button 'Refresh' in QoS Policy tab.
    author: rwei
    """
    def init(self):
        self.report = QosTab()
    
    def before(self):
        self.exp_msg = self.report.el['text fail_to_get_data'] % self.app2['name'].upper()
    
    def test_QosPolicyTabRefresh(self):
        self.reportRefreshTemp(config_req=False)
