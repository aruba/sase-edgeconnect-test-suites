import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.saasoptimization,
    pytest.mark.test_mon_saasopt_default_view
]
class TestMonSaasoptDefaultView(VxoaDefaultViewTemp,unittest.TestCase):
    """
    sel-775:Verify the default view of SaaS Optimization page
    author: zzhou
    """
        
    def init(self):
        self.page = MonSaasopt()
        self.title_section = self.page.be.icon(attr=self.page.el['icon content_title'])
        self.help_section = self.title_section
        self.verify_button_link_text_status_needed = False
        self.content_section = self.page.be.icon(attr=self.page.el['icon main_section'])
        self.target_url = {self.page.el['link widget_conf']:self.drive_data['config_url'][0]}
    
    def el_is_displayed(self):
        self.step.genInfo("verify the page line is displayed")
        pageline = self.content_section.text
        assert_true(pageline.find(self.page.el['text sub_offer']) == 0)
        
    def get_table_header(self):
        self.exp_hdrs = []
        
    def chk_table_button(self):
        assert_true(self.page.be.button(ui_name=self.page.el['button def_refresh']).is_displayed())
        assert_true(self.page.be.inputbox(ui_name=self.page.el['inputbox def_search']).is_displayed())
        
        self.step.genStep("verify the table head is correct")
        self.me_hdrs = list(self.page.be.dict_filter(self.page.el, ['table ']).values())
        self.act_me_hdrs = self.page.tb.header
        self.step.genStep("Verify the table header is correct.")
        self.step.genInfo("Expected: %s, actual: %s" % (self.me_hdrs,self.act_me_hdrs))
        assert_equal(sorted(self.me_hdrs),sorted(self.act_me_hdrs))
        
    def before(self):
        self.spa = ApplianceSession(ApMgmGlobals.getAppliance())
        self.spa.execute("saas disable")
        self.spa.close()
        time.sleep(30)
        
    def after(self):
        self.step.genStep("Open page from Configuration -> SaaS Optimization")
        self.myline = SaasOpt()
        time.sleep(10)
        self.step.genStep("enable ssas optimization ")
        self.myline.be.checkbox(ui_name=self.myline.el['checkbox def_enable_saas_opt']).set(True)
        time.sleep(1)
        self.myline.be.button(ui_name=self.myline.el['button def_apply']).click(3)
        self.myline.waitWaitingDialogInvisiable(10)
 
        self.step.genStep('reopen the saas optimization and check the status')
        self.page.menu.select()
        self.chk_table_button()
        

    def test_mon_saasopt_default_view(self):
        self.vxoaDefaultViewTemp()
        
    def tearDown(self):
        try:
            self.spa = ApplianceSession(ApMgmGlobals.getAppliance())
            self.spa.execute("saas disable")
            self.spa.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
