import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.admin_distance,
    pytest.mark.test_admin_distance_default_view
]
class TestConfAdminDistanceDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of admin distance tab
    author: llei
    """
    def init(self):
        self.page = ConfAdminDistance()
        self.exp_btn_status = {self.page.el['button refresh']:True,self.page.el['button apply']:False,self.page.el['button cancel']:False}
        self.title_section = self.page.be.icon(attr=self.page.el['icon title_section']).xpath
        self.el_section = self.page.be.icon(attr=self.page.el['icon el_section']).xpath

    def test_ConfAdminDistanceDefaultView(self):
        self.vxoaDefaultViewTemp()

    def after(self):
        toolbar_section = self.page.be.icon(attr=self.page.el['icon toolbar_section'],ignore_hidden=True).xpath
        self.step.genStep("click the link of 'BGP', go to the page of BGP")
        self.page.be.text(ui_name=self.page.el['text bgp'],section=toolbar_section).click(30)
        assert_true(self.drive_data['bgp'][0] in self.page.be.icon(attr=self.page.el['icon title_section'],comment='Title', ignore_hidden=True).text)
        self.page.menu.select()
        time.sleep(6)

        self.step.genStep("click the link of 'routes', go to the page of routes")
        self.page.be.text(ui_name=self.page.el['text routes'],section=toolbar_section).click(30)
        assert_equal(self.page.be.icon(attr=self.page.el['icon title_section'],comment='Title', ignore_hidden=True).text,self.drive_data['routes'][0])
        self.page.menu.select()
        time.sleep(6)

        self.step.genStep("click the link of 'peer_priority', go to the page of peer_priority")
        self.page.be.text(ui_name=self.page.el['text peer_priority'],section=toolbar_section).click(30)
        assert_true(self.drive_data['peer_priority'][0] in self.page.be.icon(attr=self.page.el['icon title_section'],comment='Title', ignore_hidden=True).text)
        self.page.menu.select()
        time.sleep(6)
