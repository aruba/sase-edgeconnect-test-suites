import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.userstab,
    pytest.mark.test_userstab_export
]
class TestUsersTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: wchen
    """
    def init(self):
        self.report = UsersTab()
        self.file_name = 'userManagementReport-%m-%d-%Y.csv'
        self.file_title = 'User Management Report'

    def test_usersTabExport(self):
        self.reportExportTemp()
