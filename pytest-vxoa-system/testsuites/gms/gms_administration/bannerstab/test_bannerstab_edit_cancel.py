import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.bannerstab,
    pytest.mark.test_bannerstab_edit_cancel
]
class TesBannersTabEditCancel(GmsEditCancelTemp, unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in banners tab works well.
    author: yizhang
    """

    def init(self):
        self.report = BannersTab()
        self.report.vel = self.report.be.el['vxoa_admin_user-management']

    def extra(self):
        self.login_msg=self.report.be.textarea(ui_name=self.report.vel["text banner_login_msg"], num=1)
        self.day_msg = self.report.be.textarea(ui_name=self.report.vel["text banner_day_msg"], num=2)

    def config(self):
        self.login_msg.set(genRandomChar('alphabet', 20))
        self.day_msg.set(genRandomChar('alphabet', 20))

    def getSettings(self):
        settings = []

        settings.append(self.login_msg.value)
        settings.append(self.day_msg.value)

        return settings

    def test_BannersTabEditCancel(self):
        self.gmsEditCancelTemp()
