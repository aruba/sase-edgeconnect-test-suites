import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.bannerstab,
    pytest.mark.test_bannerstab_edit_default_view
]
class TestBannersTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "Banners"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = BannersTab()
        self.report.vel = self.report.be.el['vxoa_admin_user-management']
        self.title = self.report.vel['text banner_login_msg']
    
    def after(self):
        self.step.genStep("Verify sub title and text areas are displayed.")
        assert_true(self.report.be.text(ui_name=self.report.vel['text banner_day_msg'], section=self.report.be.icon(attr=self.report.vel['icon banner_sec'], num=2).xpath).is_displayed())
        assert_true(self.report.be.textarea(section=self.report.be.icon(attr=self.report.vel['icon banner_sec'], num=2).xpath).is_displayed())
        assert_true(self.report.be.textarea(section=self.edit_section).is_displayed())
        
    def test_BannersTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
