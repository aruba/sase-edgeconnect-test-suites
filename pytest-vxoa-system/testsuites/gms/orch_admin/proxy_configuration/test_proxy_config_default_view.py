import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.proxy_config,
    pytest.mark.test_proxy_config_default_view,
    pytest.mark.sanity_test
]
class TestProxyConfigDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    GMS-10634:Verify default veiw of page "Proxy Configuration" is right.
    author: bdong
    """
    def init(self):
        self.report = ProxyConfiguration()
        self.exp_btn_status = {self.report.el['button def_apply']:False,self.report.el['button def_close']:True}
        
    def before(self):
        self.el_section = self.report.be.icon(attr=self.report.be.el['common_element']['icon whole_dlg']).xpath
        
    def after(self):
        self.step.genStep('Verify text "Optional" for user name and password is displayed.')
        assert_true(self.report.be.text(ui_name=self.report.el['text optional'], section=self.report.el['inputbox def_username']).is_displayed())
        assert_true(self.report.be.text(ui_name=self.report.el['text optional'], section=self.report.el['inputbox def_password']).is_displayed())
        self.report.be.button(ui_name=self.report.el['button def_close_x'], section=self.el_section).click()
        
    def test_ProxyConfigDefaultView(self):
        self.reportDefaultViewTemp()
        
