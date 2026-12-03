import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.pppoe,
    pytest.mark.test_pppoe_default_view
]
class TestPppoeDefaultView(VxoaDefaultViewTemp, unittest.TestCase):
    """
    VXOA-28202 [VXOA-Configuration-PPPoE]The default view of PPPoE
    author: llei
    """
    def init(self):
        self.page = ConfPppoe()
        self.exp_btn_status = {self.page.el['button def_add']:True, self.page.el['button def_cancel']:False,
                               self.page.el['button refresh']:True,self.page.el['button def_apply']:False}
        self.title_section = self.help_section = self.page.be.icon(attr=self.page.el['icon pppoe_section']).xpath

    def after(self):
        self.step.genStep("Click the link of 'deployment', go to the Deployment page")
        self.page.be.text(ui_name=self.page.el['text deployment'],section = self.page.be.icon(attr=self.page.el['icon div_link'],ignore_hidden=True).xpath).click(3)
        assert_true(self.drive_data['deployment_title'][0] in Sel().driver.current_url.lower())
        self.page.menu.select()
        time.sleep(3)
        self.step.genStep("Click the link of 'interfaces', go to the Interfaces page")
        self.page.be.text(ui_name=self.page.el['text interfaces'],section = self.page.be.icon(attr=self.page.el['icon div_link'],ignore_hidden=True).xpath).click(3)
        assert_true(self.drive_data['interfaces_title'][0] in Sel().driver.current_url.lower())
        self.page.menu.select()

    def test_pppoeDefaultView(self):
        self.vxoaDefaultViewTemp()
