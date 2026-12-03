import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.qospolicytab,
    pytest.mark.test_qospolicytab_select
]
class TestQosPolicyTabSelect(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify the items in qos table is correct when we select different appliances.
    author: rwei
    """
    def init(self):
        self.report = QosTab()
        
    def test_QosPolicyTabSelect(self):
        self.reportSelAppliancesTemp()
