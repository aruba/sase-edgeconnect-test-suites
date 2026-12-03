import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.license,
    pytest.mark.test_license_default_view
]
class TestLicenseDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of license
    author: wchen
    """
    def init(self):
        self.page = AdminLicense()
        self.exp_btn_status = {self.page.el['button def_apply']: False}
        self.help_section = self.page.be.icon(attr=self.page.el['icon license_container']).xpath
        self.el_section  = self.page.be.icon(attr=self.page.el['icon license_content']).xpath
    
    def el_is_displayed(self):
        assert_true(self.page.be.inputbox(ui_name=self.page.el['button cancel'],section=self.page.be.icon(attr=self.page.el['icon icon_button']).xpath,ignore_hidden=True).is_displayed())
        assert_true(self.page.be.inputbox(ui_name=self.page.el['inputbox license_key']).is_displayed())
        assert_true(self.page.be.button(ui_name=self.page.el['button refresh']).is_displayed())

    def test_licenseDefaultView(self):
        self.vxoaDefaultViewTemp()
