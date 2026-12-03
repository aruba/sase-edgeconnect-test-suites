import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_tunnelstab_edit_search
]
class TestTunnelsTabEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly for clicking edit.
    author:zzhou
    """
    def init(self):
        self.report = TunnelsTab()
        self.search_column = self.report.el['table tunnel_name']
        self.report.vel = self.report.be.el['vxoa_conf_app_tunnel']

    def config(self):
        self.step.genStep('Add a tunnel.')
        self.tunnel_name = genRandomChar("alphabet",8)
        name_2 = genRandomChar("alphabet",8)
        remote_ip = genIpAddr()[0]
        mode = 'gre'
        self.report.be.button(ui_name=self.report.vel['button def_add_tunnel'],section=self.edit_section).click(1)
        self.report.vtb.set(value={self.report.vel['table name']:self.tunnel_name, self.report.vel['table remote_ip']:remote_ip, self.report.vel['table mode']:mode})
        self.report.be.button(ui_name=self.report.vel['button def_add_tunnel'],section=self.edit_section).click(1)
        self.report.vtb.set(value={self.report.vel['table name']:name_2})

    def restore(self):
        self.report.vtb.delete()

    def test_TunnelsTabEditSearch(self):
        self.reportEditSearchTemp()
        
