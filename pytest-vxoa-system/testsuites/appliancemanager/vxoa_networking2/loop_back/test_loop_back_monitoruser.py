import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.loop_back,
    pytest.mark.test_loop_back_monitoruser
]
class TestLoopBackMonitoruser(VxoaMonitorUserTemp, unittest.TestCase):
    """
    VXOA-49405: [VXOA-Configuration-Loopback] Verify the user role for Loopback page works well
    author: jlin
    """

    def init(self):
        self.page = ConfLoopback()

    def config(self):
        self.step.genStep("Click the Add button")
        self.page.be.button(ui_name=self.page.el["button def_add"], section=self.page.el["text title"]).click()

        self.step.genStep("Add a new interface")
        interface_sec = self.page.be.icon(attr=self.page.el["icon lookback_interface_dialog"]).xpath
        self.page.be.inputbox(ui_name=self.page.el["inputbox sub_lo"], seciton=interface_sec).set('1')
        # IP input
        self.page.be.inputbox(attr=self.page.el["icon lookback_interface_dialog"], num=3).set((lab_credentials.get('ip_0013')))
        # Mask input
        self.page.be.inputbox(attr=self.page.el["icon lookback_interface_dialog"], num=4).set('1')
        self.page.be.icon(attr=self.page.el['icon btn_add']).click()

    def test_loop_back_monitoruser(self):
        self.vxoaMonitorUserTemp()
