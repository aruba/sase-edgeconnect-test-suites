import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.vrrptab,
    pytest.mark.test_vrrptab_edit_apply
]
class TestVRRPTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in VRRP tab works well.
    author: llei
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
    
    def config(self):
        self.columns = [self.report.el['table edit'],self.report.el['table state_uptime']]

        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.vtb.delete()
        time.sleep(10)
        self.report.be.button(ui_name=self.report.vel['button add']).click()
        gid = random.randint(51,255)
        virtual_ip = genIpAddr()[0]
        opr_stat = "Up"
        self.report.vtb.set(value={self.report.vel['table group_id']:gid, self.report.vel['table admin']:opr_stat,self.report.vel['table virtual_ip']:virtual_ip})

        self.conf_settings = [self.app_name, str(gid), 'wan0', 'init', opr_stat, virtual_ip,'1','128','Yes','0.0.0.0','00:00:00:00:00:00','0','No']
        self.step.genInfo("self.conf_settings===%s."%self.conf_settings)
    
    def rebootAppliance(self):
        time.sleep(30)
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()

    def restore(self):
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'bridge'))
        spsession.close()

    
    def test_VRRPTabEditApply(self):
        self.gmsEditApplyTemp()
