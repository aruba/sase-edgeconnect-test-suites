import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.licensetab,
    pytest.mark.test_licensetab_edit_default_view
]
class TestLicenseTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "Licenses"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = Licensestab()
        self.report.vel = self.report.be.el['vxoa_admin_license']
        self.def_keys = ['inputbox license_key', 'text def_cur_license', 'text def_start_date', 'text def_end_date', 'text def_portal_regist', 'text def_model', 'text def_serial_num']
        self.dialog_title = "License - %s" % self.app_name
        
    def test_LicenseTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
