import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.qospolicytab,
    pytest.mark.test_qospolicytab_search
]
class TestQosPolicyTabSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: rwei
    """
    def init(self):
        self.report = QosTab()
    
    def test_QosPolicyTabSearch(self):
        self.reportSearchTemp()
