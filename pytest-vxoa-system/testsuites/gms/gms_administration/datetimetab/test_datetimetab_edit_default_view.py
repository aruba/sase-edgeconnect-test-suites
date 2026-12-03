import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.datetimetab,
    pytest.mark.test_datetimetab_edit_default_view
]
class TestDateTimeTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "DateTime"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = DateTimeTab()
        self.report.vel = self.report.be.el['vxoa_admin_datetime']
        self.exp_btn_status = {self.report.vel['button def_add']:True}
        
    def test_DateTimeTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
