import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.interfacetab,
    pytest.mark.test_interfacetab_edit_cancel
]
class TestInterfaceTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in Interface tab works well.
    author: yizhang
    """
    def init(self):
        self.report = InterfaceTab()
        self.report.vel = self.report.be.el['vxoa_conf_interfaces']
    
    def extra(self):
        self.report.vtb = self.report.tb(table=self.edit_section, index=self.report.vel['table name'])
    
    def config(self):
        self.report.vtb.set(row='mgmt0', value={self.report.vel['table admin']:'down', self.report.vel['table mtu']:random.randint(700,9000), self.report.vel['table mac']:'Unassigned'})

    def getSettings(self):
        settings = []
        settings.append(sorted(self.report.vtb.data()))
        return settings
        
    def test_InterfaceTabEditCancel(self):
        self.gmsEditCancelTemp()
