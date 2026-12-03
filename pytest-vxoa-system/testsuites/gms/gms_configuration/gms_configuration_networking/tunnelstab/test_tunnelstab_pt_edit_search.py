import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_tunnelstab_pt_edit_search
]
class TestTunnelsTabPtEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly for passthrough tunnels.
    author: zzhou
    """
    def init(self):
        self.report = TunnelsTab()
        self.search_column = self.report.el['table pt_pt_tunnel']
        self.report.vel=self.report.be.el['vxoa_conf_app_tunnel']

    def before(self):
        self.step.genStep('Create default pass through tunnels on appliance A and B.')
        self.spa = ApMgmGlobals.getAppliance()
        self.spb = ApMgmGlobals.getOtherAppliance()
        self.spas = ApplianceSession(self.spa)
        self.spbs = ApplianceSession(self.spb)
        createPtTunnels([self.spas, self.spbs])
        time.sleep(8)

        self.step.genStep('Switch to passthrough tunnel table.')
        self.report.be.button(ui_name=self.report.el['button def_passthrough']).click(2)
        
    def config(self):
        self.tunnel_name = genRandomChar("alphabet",8)
        name_2 = genRandomChar("alphabet",8)
        self.report.be.button(ui_name=self.report.vel['button def_add_tunnel'],section=self.edit_section).click(1)
        self.report.vtb.set(value={self.report.vel['table pt_pt_tunnel']:self.tunnel_name})
        self.report.be.button(ui_name=self.report.vel['button def_add_tunnel'],section=self.edit_section).click(1)
        self.report.vtb.set(value={self.report.vel['table pt_pt_tunnel']:name_2})
        
    def restore(self):
        self.report.vtb.delete()
        self.step.genStep('Delete passthrough tunnel and close sessions.')
        self.spas.execute('no interface tunnel ptt1')
        self.spbs.execute('no interface tunnel ptt2')
        self.spas.close()
        self.spbs.close()
    
    def test_TunnelsTabPtEditSearch(self):
        self.reportEditSearchTemp()


            
        
