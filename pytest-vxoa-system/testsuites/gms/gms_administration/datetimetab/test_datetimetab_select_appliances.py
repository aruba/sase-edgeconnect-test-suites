import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.datetimetab,
    pytest.mark.test_datetimetab_select_appliances
]
class TestDateTimeTabSelectAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify DateTime report is correct when selecting different appliances.
    author: rwei
    """
    def init(self):
        self.report = DateTimeTab()
    
    def test_DateTimeTabSelectAppliances(self):
        self.reportSelAppliancesTemp()
