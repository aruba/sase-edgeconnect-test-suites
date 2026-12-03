import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_tunnelstab_pt_edit_cancel
]
class TestTunnelsTabPtEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in Tunnels - Passthrough tab works well.
    author: yizhang
    """
    def init(self):
        self.report = TunnelsTab()
        self.report.vel = self.report.be.el['vxoa_conf_app_tunnel']
    
    def before(self):
        self.step.genStep('Switch to passthrough tunnel table.')
        self.report.be.button(ui_name=self.report.el['button def_passthrough']).click(2)
    
    def extra(self):
        self.report.vtb = self.report.tb(table=self.report.be.icon(attr=self.report.vel['icon grid_ctn'],ignore_hidden=True).xpath)
    
    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add_tunnel']).click()
        self.report.vtb.set(value={self.report.vel['table pt_pt_tunnel']:genRandomChar('alphabet', 8), self.report.vel['table pt_remote_ip']:genIpAddr()[0]})
        self.report.be.checkbox(ui_name=self.report.vel['checkbox def_use_subnet']).set(False)
        
    def getSettings(self):
        settings = []
        settings.append(self.report.be.checkbox(ui_name=self.report.vel['checkbox def_use_subnet']).value)
        settings.append(sorted(self.report.vtb.data()))
        return settings
        
    def test_TunnelsTabPtEditCancel(self):
        self.gmsEditCancelTemp()
