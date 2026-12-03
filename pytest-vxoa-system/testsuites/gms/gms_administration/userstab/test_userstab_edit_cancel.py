import pytest
import lab_credentials
from api.common.gms_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.userstab,
    pytest.mark.test_userstab_edit_cancel
]
class TestUsersTabEditCancel(GmsEditCancelTemp, unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in users tab works well.
    author: yizhang
    """

    def init(self):
        self.report = UsersTab()
        self.report.vel = self.report.be.el['vxoa_admin_users']

    def extra(self):
        self.report.vtb = self.report.tb(table=self.edit_section)

    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add']).click()
        self.report.vtb.set(
            value={self.report.vel['table ua_user_name']: genRandomChar('alphabet', 6), self.report.vel['table ua_capability']: '',
                   self.report.vel['table ua_pwd']: lab_credentials.get('test_user_password'), self.report.vel['table ua_confirm_pwd']: lab_credentials.get('test_user_password'),
                   self.report.vel['table ua_enabled']: False})

    def getSettings(self):
        return self.report.vtb.data()

    def test_UsersTabEditCancel(self):
        self.gmsEditCancelTemp()
