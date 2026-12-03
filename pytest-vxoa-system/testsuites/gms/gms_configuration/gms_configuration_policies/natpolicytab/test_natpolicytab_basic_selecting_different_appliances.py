import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_basic_selecting_different_appliances
]
class TestNatPolicyTabBasicSelectingDifferentAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    sel-1312:Verfiy select appliance on Basic page
    author: llei
    """
    def init(self):
        self.report = NatpolicyTab(True)
        
    def test_natPolicyTabBasicSelectingDifferentAppliances(self):
        self.reportSelAppliancesTemp()
