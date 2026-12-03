import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.netflowtab,
    pytest.mark.test_netflowtab_edit_default_view
]
class TestNetFlowTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "NetFlow"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = NetFlowTab()
        self.report.vel = self.report.be.el['vxoa_admin_netflow']
        self.exp_btn_status = {self.report.vel['button def_add']:False}
    
    def after(self):
        self.step.genStep("Verify all Traffic Type are displayed.")
        assert_false(self.report.be.checkbox(ui_name=self.report.vel['checkbox wan_tx'], ignore_hidden=True).is_enabled())
        assert_false(self.report.be.checkbox(ui_name=self.report.vel['checkbox wan_rx'], ignore_hidden=True, num=2).is_enabled())
        assert_false(self.report.be.checkbox(ui_name=self.report.vel['checkbox lan_tx'], ignore_hidden=True, num=3).is_enabled())
        assert_false(self.report.be.checkbox(ui_name=self.report.vel['checkbox lan_rx'], ignore_hidden=True, num=4).is_enabled())
    
    def test_NetFlowTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
