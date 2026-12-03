import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.snmptab,
    pytest.mark.TestSNMPTabSelectAppliances
]
class TestSNMPTabSelectAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify SNMP report is displayed correctly when selecting different appliances.
    author:yizhang
    """
    def init(self):
        self.report = SNMPTab()
    
    def test_SNMPTabSelectAppliances(self):
        self.reportSelAppliancesTemp()
