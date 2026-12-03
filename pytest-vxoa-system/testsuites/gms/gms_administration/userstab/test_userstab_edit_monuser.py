import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.userstab,
    pytest.mark.test_userstab_edit_monuser
]
class TestUsersTabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in Users Report
    author: zzhou
    """
    def init(self):
        self.report = UsersTab()
        
    def test_usersTabEditMonuser(self):
        self.reportEditMonUserTemp()
