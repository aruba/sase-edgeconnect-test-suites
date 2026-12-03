import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.pppoetab,
    pytest.mark.test_pppoe_tab_default_view
]
class TestpppoeTabDefaultView(ReportDefaultViewTemp, unittest.TestCase):
    """
    GMS-10576 [GMS-Configuration-PPPoE]The default view of PPPoE
    author: llei
    """
    def init(self):
        self.report = Pppoetab()
        self.tab = TabNav()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}
        self.el_section = self.report.el['text def_title']
        self.gms_menu = Menu()

    def after(self):
        self.step.genStep("Click the link 'Interfaces', verify the page will go to 'Interfaces'.")
        self.report.be.text(ui_name=self.report.el['text def_link_interfaces'],section=self.report.be.icon(attr=self.report.el['icon pppoe_toolbar'],ignore_hidden=True).xpath).click(1)
        now_tab = self.tab.activeTab()
        assert_true(self.report.el['text def_link_interfaces'] in now_tab)

        self.gms_menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        time.sleep(30)

        self.step.genStep("Click the link 'Deployment', verify the page will go to 'Deployment'.")
        self.report.be.text(ui_name=self.report.el['text def_link_deployment'],section=self.report.be.icon(attr=self.report.el['icon pppoe_toolbar'],ignore_hidden=True).xpath).click(1)
        now_tab = self.tab.activeTab()
        assert_true(self.report.el['text def_link_deployment'] in now_tab)

    def test_pppoeTabDefaultView(self):
        self.reportDefaultViewTemp()
            
        

