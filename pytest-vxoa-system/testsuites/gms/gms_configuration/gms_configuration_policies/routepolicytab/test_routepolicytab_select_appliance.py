import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.routepolicytab,
    pytest.mark.test_routepolicytab_select_appliance
]
class TestRoutePolicyTabSelectAppliance(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify the data in Route Policy table is correct when we select different appliances
    author: rwei
    """
    def init(self):
        self.report = RoutePolicyTab()
        
    def test_routePolicyTabSelectAppliance(self):
        self.reportSelAppliancesTemp()
