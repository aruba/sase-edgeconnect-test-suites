import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.softwareversiontab,
    pytest.mark.softwareversionTC_02,
    pytest.mark.sanity_test
]
class TestSoftwareVersionDefaultView(ReportDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of the Software Version tab
    author: yizhang
    """
    def init(self):
        self.report = SoftwareVersionTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True,self.report.el['button def_select_an_action']:True}
       
    def test_SoftwareVersionDefaultView(self):
        self.reportDefaultViewTemp()
