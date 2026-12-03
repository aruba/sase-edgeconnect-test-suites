import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_advanced_selecting_different_appliances
]
class TestNatPolicyTabAdvancedSelectingDifferentAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    sel-1313:Verfiy select appliance on Advanced page
    author: llei
    """
    def init(self):
        self.report = NatpolicyTab(False)
        
    def test_natPolicyTabAdvancedSelectingDifferentAppliances(self):
        self.reportSelAppliancesTemp()
