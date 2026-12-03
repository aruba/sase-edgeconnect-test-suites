import pytest
import lab_credentials
from api.common.gms_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.userstab,
    pytest.mark.test_userstab_edit_apply
]
class TestUsersTabEditApply(GmsEditApplyTemp, unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in users tab works well.
    author: llei
    """

    def init(self):
        self.report = UsersTab()
        self.report.vel = self.report.be.el['vxoa_admin_users']

    def config(self):
        self.report.vtb = self.report.tb(table=self.edit_section)

        self.report.be.button(ui_name=self.report.vel['button def_add']).click()
        ua_user_name = genRandomChar('alphabet', 6)
        ua_capability = 'admin'
        ua_pwd = lab_credentials.get('test_user_password')
        ua_confirm_pwd = lab_credentials.get('test_user_password')
        ua_enabled = False
        self.report.vtb.set(
            value={self.report.vel['table ua_user_name']: ua_user_name, self.report.vel['table ua_capability']: ua_capability,
                   self.report.vel['table ua_pwd']: ua_pwd, self.report.vel['table ua_confirm_pwd']: ua_confirm_pwd,
                   self.report.vel['table ua_enabled']: ua_enabled})

        self.conf_settings = [self.app_name, ua_user_name,ua_capability, 'No']
        self.step.genInfo("self.conf_settings===%s."%self.conf_settings)

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_UsersTabEditApply(self):
        self.gmsEditApplyTemp()
