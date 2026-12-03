import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.qospolicytab,
    pytest.mark.test_qospolicytab_link
]
class TestQosPolicyTabLink(ReportTemplateLinkTemp,unittest.TestCase):
    """
    Verify navigate to templates tab when clicking on link in QoS Policy tab.
    author: rwei
    """
    def init(self):
        self.report = QosTab()
        self.temp = self.tg.el['link tn_qos_policies']
        
    def test_QosPolicyTabLink(self):
        self.reportTemplateLinkTemp()
