import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.vrrptab,
    pytest.mark.test_vrrptab_edit_cancel
]
class TestVRRPTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in VRRP tab works well.
    author: yizhang
    """
    def init(self):
        self.report = VRRPTab()
        self.report.vel = self.report.be.el['vxoa_conf_vrrp']
        
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'router'))
        spsession.close()
        spsession2 = ApplianceSession(self.app)
        spsession2.execute("interface wan0 vrrp %s ip %s" % (random.randint(1,100), genIpAddr()[0]))
        spsession2.close()
        time.sleep(10)
    
    def extra(self):
        self.report.vtb = self.report.tb(table=self.edit_section)
    
    def config(self):
        self.report.be.button(ui_name=self.report.vel['button add']).click()
        self.report.vtb.set(value={self.report.vel['table group_id']:random.randint(1,255), self.report.vel['table virtual_ip']:genIpAddr()[0]})
        
    def getSettings(self):
        settings = []
        settings.append(sorted(self.report.vtb.data()))
        return settings
    
    def restore(self):
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'bridge'))
        spsession.close()
    
    def test_VRRPTabEditCancel(self):
        self.gmsEditCancelTemp()
