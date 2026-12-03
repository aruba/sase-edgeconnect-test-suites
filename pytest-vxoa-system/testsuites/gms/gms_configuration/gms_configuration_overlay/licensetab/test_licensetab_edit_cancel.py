import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.licensetab,
    pytest.mark.test_licensetab_edit_cancel
]
class TestLicenseTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in Licenses tab works well.
    author: yizhang
    """
    def init(self):
        self.report = Licensestab()
        self.report.vel = self.report.be.el['vxoa_admin_license']
    
    def config(self):
        self.report.be.inputbox(ui_name=self.report.vel['inputbox license_key'], section=self.edit_section).set(genRandomChar('alphabet', 8))
    
    def verifyApplyCancelButtons(self, enabled=True):
        button_set = self.report.be.icon(attr=self.common_el['icon btn_set'], section=self.edit_section).xpath
        self.step.genStep("Verify button Apply is disabled.")
        self.step.genStep("Verify button Cancel is %s." % ("enabled" if enabled else "disabled"))
        self.apply_btn = self.report.be.button(ui_name=self.common_el['button apply'], section=button_set)
        self.cancel_btn = self.report.be.button(ui_name=self.common_el['button cancel'], section=button_set)
        assert_true(self.apply_btn.is_enabled() == False and self.cancel_btn.is_enabled() == enabled)
        
    def getSettings(self):
        settings = []
        settings.append(self.report.be.inputbox(ui_name=self.report.vel['inputbox license_key'], section=self.edit_section).value)
        return settings
    
    def test_LicenseTabEditCancel(self):
        self.gmsEditCancelTemp()
