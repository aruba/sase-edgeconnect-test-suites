import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.userstab,
    pytest.mark.test_userstab_refresh
]
class TestUsersTabRefresh(ReportRefreshTemp,unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" button.
    author: wchen
    """
    def init(self):
        self.report = UsersTab()

    def test_usersTabRefresh(self):
        self.reportRefreshTemp()
