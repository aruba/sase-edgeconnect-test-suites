import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.userstab,
    pytest.mark.test_userstab_default_view,
    pytest.mark.sanity_test
]
class TestUsersTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Users Report
    author: wchen
    """
    def init(self):
        self.report = UsersTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        
    def test_usersTabDefaultView(self):
        self.reportDefaultViewTemp()
