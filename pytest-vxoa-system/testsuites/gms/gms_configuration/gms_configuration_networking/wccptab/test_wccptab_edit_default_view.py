import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.wccptab,
    pytest.mark.test_wccptab_edit_default_view
]
class TestWCCPTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "WCCP"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = WccpTab()
        self.report.vel = self.report.be.el['vxoa_conf_wccp']
        self.exp_btn_status = {self.report.vel['button def_add_sg']:True, self.report.vel['button def_refresh']:True}
        
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'router'))
        spsession.close()
        spsession2 = ApplianceSession(self.app)
        spsession2.execute("wccp %s router %s protocol tcp interface wan0" % (random.randint(50, 100), genIpAddr()[0]))
        spsession2.close()
       
    def before(self):
        self.step.genStep("Click on button 'Refresh from appliance'.")
        self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
        self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
        self.report.waitProgressBarInvisiable()
    
    def restore(self):
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'bridge'))
        spsession.close()
    
    def test_WCCPTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
