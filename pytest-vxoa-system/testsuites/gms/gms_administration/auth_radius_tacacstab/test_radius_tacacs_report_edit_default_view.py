import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.authreport,
    pytest.mark.test_radius_tacacs_report_edit_default_view
]
class TestRadiusTacacsReportEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "Auth/RADIUS/TACACS+ - RADIUS and TACACS"  Edit dialog is correct.
    author: yizhang
    """
    def init(self):
        self.report = AuthTab(False)
        self.report.vel = self.report.be.el['vxoa_admin_auth']
        self.def_keys = ['text def_order_title', 'text def_radius_server_title', 'text def_tacacs_server_title']
    
    def before(self):
        self.step.genStep('Click on button "%s" to change to report "%s".' % (self.report.el['button def_radius_tacacs'], self.report.el['text title']))
        self.report.be.button(ui_name=self.report.el['button def_radius_tacacs']).click(1)
    
    def verifyTable(self):
        self.step.genStep("Verify table header of '%s' is correct." % self.report.vel['text def_radius_server_title'])
        exp_hdr = sorted(self.report.be.dict_filter(self.report.vel, 'table r').values())
        self.report.vtb = self.report.tb(table=self.report.vel['text def_radius_server_title'])
        act_hdr = sorted([x for x in self.report.vtb.header if x])
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(exp_hdr,act_hdr)
        
        self.step.genStep("Verify table header of '%s' is correct." % self.report.vel['text def_tacacs_server_title'])
        exp_hdr = sorted(self.report.be.dict_filter(self.report.vel, 'table t').values())
        self.report.vtb = self.report.tb(table=self.report.vel['text def_tacacs_server_title'])
        act_hdr = sorted([x for x in self.report.vtb.header if x])
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(exp_hdr,act_hdr)
    
    def after(self):
        self.step.genStep("Verify selectors are displayed.")
        for key,val in list(self.report.be.dict_filter(self.report.vel, 'select def').items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=self.report.be.icon(attr=self.report.vel['section auth_content']).xpath, axes='following-sibling').is_displayed())
        self.step.genStep("Verify add buttons are displayed and enabled.")
        r_add = self.report.be.button(ui_name=self.report.vel['button def_radius_server_add'], section=self.report.vel['text def_radius_server_title'])
        assert_true(r_add.is_displayed() and r_add.is_enabled)
        t_add = self.report.be.button(ui_name=self.report.vel['button def_tacacs_server_add'], section=self.report.vel['text def_tacacs_server_title'])
        assert_true(t_add.is_displayed() and t_add.is_enabled)
        self.step.genStep("Verify title '%s' is displayed." % self.report.vel['text def_auth_title'])
        assert_true(self.report.be.text(ui_name=self.report.vel['text def_auth_title'], section=self.edit_section, num=2).is_displayed())
        
    def test_RadiusTacacsReportEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
