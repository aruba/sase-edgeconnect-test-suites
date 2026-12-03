import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.wccptab,
    pytest.mark.test_wccptab_edit_apply
]
class TestWCCPTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in WCCP tab works well.
    author: llei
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
    
    def config(self):
        self.columns = [self.report.el['table edit'],self.report.el['table ad_settings']]

        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.vtb.delete()
        time.sleep(10)
        self.report.be.button(ui_name=self.report.vel['button def_add_sg']).click()
        gid = random.randint(51,255)
        route_ip = genIpAddr()[0]
        opr_stat = "up"
        self.report.vtb.set(value={self.report.vel['table gid']:gid, self.report.vel['table admin']:opr_stat,self.report.vel['table router_ip']:route_ip})

        self.conf_settings = [self.app_name, str(gid), 'unknown', opr_stat, route_ip,'tcp','wan0','ios','either']
        self.step.genInfo("self.conf_settings===%s."%self.conf_settings)
    
    def rebootAppliance(self):
        time.sleep(30)
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()

    def restore(self):
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'bridge'))
        spsession.close()

    
    def test_WCCPTabEditApply(self):
        self.gmsEditApplyTemp()
