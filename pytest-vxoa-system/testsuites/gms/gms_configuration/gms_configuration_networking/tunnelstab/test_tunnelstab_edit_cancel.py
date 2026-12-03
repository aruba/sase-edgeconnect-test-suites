import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_tunnelstab_edit_cancel
]
class TestTunnelsTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in Tunnels tab works well.
    author: yizhang
    """
    def init(self):
        self.report = TunnelsTab()
        self.report.vel = self.report.be.el['vxoa_conf_app_tunnel']
    
    def extra(self):
        self.report.vtb = self.report.tb(table=self.report.be.icon(attr=self.report.vel['icon grid_ctn'],ignore_hidden=True).xpath)
    
    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add_tunnel']).click()
        self.report.vtb.set(value={self.report.vel['table name']:genRandomChar('alphabet', 8), self.report.vel['table remote_ip']:genIpAddr()[0]})
        self.report.be.checkbox(ui_name=self.report.vel['checkbox def_use_subnet']).set(False)
        
    def getSettings(self):
        settings = []
        settings.append(self.report.be.checkbox(ui_name=self.report.vel['checkbox def_use_subnet']).value)
        settings.append(sorted(self.report.vtb.data()))
        return settings
        
    def test_TunnelsTabEditCancel(self):
        self.gmsEditCancelTemp()
