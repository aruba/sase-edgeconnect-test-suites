import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.userstab,
    pytest.mark.test_userstab_selecting_different_appliances
]
class TestUsersTabSelectingDifferentAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify Users report is displayed correctly when selecting different appliances.
    author: wchen
    """
    def init(self):
        self.report = UsersTab()
        
    def test_usersTabSelectingDifferentAppliances(self):
        self.reportSelAppliancesTemp()
