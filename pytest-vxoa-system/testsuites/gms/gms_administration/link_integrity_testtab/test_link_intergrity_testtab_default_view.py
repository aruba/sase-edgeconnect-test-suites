import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.link_integrity_testtab,
    pytest.mark.test_link_integrity_testtab_default_view,
    pytest.mark.sanity_test
]
class TestLinkIntegritytesttabDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of link integrity test tab
    author: zzhou
    """
    def init(self):
        self.report = LinkIntegrityTesttab()
        self.exp_btn_status = {}
        
    def before(self):
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        self.help_link = True
        self.input_section = self.report.be.icon(attr=self.report.el['icon band_b'],ignore_hidden=True).xpath
        in_band = self.report.be.inputbox(ui_name=self.report.el['inputbox def_bandwidth_a'],section=self.input_section)
        assert_true(in_band.is_displayed() and in_band.is_enabled())
        self.step.genStep("verify the select elements under link integrity test")
        assert_equal(self.drive_data['test_pro'],self.report.be.select(ui_name=self.report.el['select def_test_program'],section = self.el_section).options)
        assert_true(self.drive_data['mode'][0] in self.report.be.select(ui_name=self.report.el['select def_mode'],section = self.el_section).options)
        assert_true(self.drive_data['mode'][1] in self.report.be.select(ui_name=self.report.el['select def_mode'],section = self.el_section).options)

        self.step.genStep("verify the system name under link integrity test")
        self.sp1 = ApMgmGlobals.getAppliance()
        self.sp2 = ApMgmGlobals.getOtherAppliance()
        self.sp1_sess = ApplianceSession(self.sp1)
        self.sp2_sess = ApplianceSession(self.sp2)
        sp1_name = getSystemInfo(self.sp1_sess)["System Name"]
        sp2_name = getSystemInfo(self.sp2_sess)["System Name"]
        app_b_name = self.report.be.icon(attr=self.report.el['icon app_b']).text
        app_a_name = self.report.be.icon(attr=self.report.el['icon app_a']).text 
        assert_true(sp1_name in app_b_name or sp2_name in app_b_name)
        assert_true(sp1_name in app_a_name or sp2_name in app_a_name) 
        self.sp1_sess.close()
        self.sp2_sess.close()
        
        text_num = self.report.el['text bandwidth'] % (sp2_name,sp1_name)
        sp2_num = self.report.el['text bandwidth'] % (sp1_name,sp2_name)
        assert_true((text_num or sp2_num) in self.report.be.icon(attr=self.report.el['icon contain'],section=self.el_section).text)

        
    def test_linkintegritytesttabDefaultView(self):
        self.reportDefaultViewTemp()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
