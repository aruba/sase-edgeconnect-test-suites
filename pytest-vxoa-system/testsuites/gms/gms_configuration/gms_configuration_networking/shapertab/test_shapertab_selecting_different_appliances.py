import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_selecting_different_appliances
]
class TestShaperTabSelectingDifferentAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify Shaper report is displayed correctly when selecting different appliances.
    author: wchen
    """
    def init(self):
        self.report = ShaperTab()
        
    def test_shaperTabSelectingDifferentAppliances(self):
        self.reportSelAppliancesTemp()
