import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.bgptab,
    pytest.mark.test_bgptab_default_view,
    pytest.mark.sanity_test
]
class TestBgpTabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of bgp tab.
    author: zzhou
    """
    def init(self):
        self.report = BgpTab()
        self.tab = TabNav()
        self.page = SubnetsTab()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}
       
    def before(self):
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        
    def after(self):
        self.step.genStep("Click the link 'Edit subnet', verify the page will go to 'Subnet'.")
        self.report.be.text(ui_name=self.report.el['text def_subnet'],section=self.el_section).click(1)
        now_tab = self.tab.activeTab()
        assert_true(self.report.el['text def_subnet'] in now_tab)
        
        self.page.be.icon(attr=self.page.el['icon close_bt'],ignore_hidden=True).click(1)
        
        self.step.genStep("Click the link ' Peer priority', verify the page will go to 'Peer priority'.")
        self.report.be.text(ui_name=self.report.el['text def_peer'],section=self.el_section).click(1)
        now_tab_peer = self.tab.activeTab()
        assert_true(self.report.el['text def_peer'] in now_tab_peer)

    def test_BgpTabDefaultView(self):
        self.reportDefaultViewTemp()
