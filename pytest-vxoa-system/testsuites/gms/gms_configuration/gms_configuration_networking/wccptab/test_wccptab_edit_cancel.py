import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.wccptab,
    pytest.mark.test_wccptab_edit_cancel
]
class TestWCCPTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in WCCP tab works well.
    author: yizhang
    """
    def init(self):
        self.report = WccpTab()
        self.report.vel = self.report.be.el['vxoa_conf_wccp']
        
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'router'))
        spsession.close()
        spsession2 = ApplianceSession(self.app)
        spsession2.execute("wccp %s router %s protocol tcp interface wan0" % (random.randint(50, 100), genIpAddr()[0]))
        spsession2.close()
        time.sleep(10)
    
    def extra(self):
        self.report.vtb = self.report.tb(table=self.edit_section)
    
    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add_sg']).click()
        self.report.vtb.set(value={self.report.vel['table gid']:random.randint(51,255), self.report.vel['table router_ip']:genIpAddr()[0]})
        
    def getSettings(self):
        settings = []
        settings.append(sorted(self.report.vtb.data()))
        return settings
    
    def restore(self):
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'bridge'))
        spsession.close()
    
    def test_WCCPTabEditCancel(self):
        self.gmsEditCancelTemp()
