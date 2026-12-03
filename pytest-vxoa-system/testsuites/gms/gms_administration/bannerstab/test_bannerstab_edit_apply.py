import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.bannerstab,
    pytest.mark.test_bannerstab_edit_apply
]
class TesBannersTabEditApply(GmsEditApplyTemp, unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in banners tab works well.
    author: llei
    """

    def init(self):
        self.report = BannersTab()
        self.report.vel = self.report.be.el['vxoa_admin_user-management']

    def config(self):
        self.login_msg=self.report.be.textarea(ui_name=self.report.vel["text banner_login_msg"], num=1)
        self.day_msg = self.report.be.textarea(ui_name=self.report.vel["text banner_day_msg"], num=2)
        banner_login_msg = genRandomChar('alphabet', 20)
        banner_day_msg = genRandomChar('alphabet', 20)
        self.login_msg.set(banner_login_msg)
        self.day_msg.set(banner_day_msg)

        self.conf_settings = [self.app_name, banner_login_msg, banner_day_msg]
        self.step.genInfo("self.conf_settings===%s."%self.conf_settings)

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.login_msg=self.report.be.textarea(ui_name=self.report.vel["text banner_login_msg"], num=1)
        self.day_msg = self.report.be.textarea(ui_name=self.report.vel["text banner_day_msg"], num=2)
        self.login_msg.set('')
        self.day_msg.set('')
        self.report.be.button(ui_name=self.report.vel['button apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_BannersTabEditApply(self):
        self.gmsEditApplyTemp()
