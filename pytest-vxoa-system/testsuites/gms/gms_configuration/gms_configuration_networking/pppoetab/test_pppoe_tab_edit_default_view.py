import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.pppoetab,
    pytest.mark.test_pppoetab_edit_default_view
]
class TestpppoeTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "PPPoE"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = Pppoetab()
        self.report.vel = self.report.be.el['vxoa_conf_pppoe'] 
        self.def_keys = ['button def_add']
        self.exp_btn_status = {self.report.vel['button def_add']:True}
        self.help_link = False
        
    def before(self):
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'router'))
        spsession.close()
        self.step.genStep("Click on button 'Refresh from appliance'.")
        self.report.be.button(ui_name=self.report.el['button def_select_an_action']).click()
        self.report.be.link(ui_name=self.report.el['link refresh_from_app']).click()
        self.report.waitProgressBarInvisiable()
    
    def restore(self):
        spsession = ApplianceSession(self.app)
        assert_true(setSystemMode(spsession, 'bridge'))
        spsession.close()
    
    def extra(self):
        self.edit_sec = self.report.be.icon(attr=self.report.el['icon edit_dialog'])
        self.edit_section = self.edit_sec.xpath
    
    def test_pppoeTabEditDefaultView(self):
        self.tree.select("%s (%s)" % (self.app['mgmt_addr'], self.app_name))
        self.step.genStep("Click Edit icon.")
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=1)
        self.step.genStep("Verify msg '%s' is displayed." % self.report.el['text not_inline_router'])
        msg_bar = self.report.be.icon(attr=self.common_el['icon global_msg'])
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.el['text not_inline_router'])
        self.step.genStep("Verify edit dialog is not displayed.")
        assert_false(self.report.be.icon(attr=self.report.el['icon edit_dialog']).is_displayed())
        self.gmsEditDefaultViewTemp()
