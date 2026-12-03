import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.datetimetab,
    pytest.mark.test_datetimetab_default_view,
    pytest.mark.sanity_test
]
class TestDateTimeTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of DateTime tab
    author: rwei
    """
    def init(self):
        self.report = DateTimeTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}
        
    def test_DateTimeTabDefaultView(self):
        self.reportDefaultViewTemp()
