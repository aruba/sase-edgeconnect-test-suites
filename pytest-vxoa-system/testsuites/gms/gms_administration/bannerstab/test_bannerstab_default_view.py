import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.bannerstab,
    pytest.mark.test_bannerstab_default_view,
    pytest.mark.sanity_test
]
class TestBannersTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Banners Report
    author: xjiang
    """
    def init(self):
        self.report = BannersTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
        
    def test_bannersTabDefaultView(self):
        self.reportDefaultViewTemp()
