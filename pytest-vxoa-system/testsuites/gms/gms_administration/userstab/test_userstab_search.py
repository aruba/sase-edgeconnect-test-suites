import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.userstab,
    pytest.mark.test_userstab_search
]
class TestUsersTabSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: wchen
    """
    def init(self):
        self.report = UsersTab()
        
    def test_usersTabSearch(self):
        self.reportSearchTemp()
