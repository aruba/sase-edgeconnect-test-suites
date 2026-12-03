import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_summary_default_view,
    pytest.mark.sanity_test
]
class TestDeploymentTabSummaryDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of deployment-summary Report
    author: llei
    """
    def init(self):
        self.report = DeploymentTab()
        self.tab = TabNav()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}
        
    def before(self):
        self.step.genStep("Verify '%s' view is selected." % self.report.el['button def_summary'])
        assert_true(self.report.be.el['common_element']['icon active_status'] in self.report.be.button(ui_name=self.report.el['button def_summary']).loc.get_attribute('class'))
    
    def after(self):
        self.step.genStep("Click the link 'Edit Deployment Profiles', verify the page will go to 'Deployment Profiles'.")
        self.report.be.text(ui_name=self.report.el['text def_edit_deployment_profiles']).click(1)
        now_tab = self.tab.activeTab()
        assert_true(self.report.el['text deployment_profiles'] in now_tab)
    
    def verifyTable(self):
        self.step.genStep("Verify table header is correct.")
        exp_hdr = list(self.report.be.dict_filter(self.report.el, ['table s_']).values())
        exp_hdr.insert(0,'Edit')
        exp_hdr.insert(0,'Appliance Name')
        act_hdr = [x for x in self.report.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
                
    def test_deploymentTabSummaryDefaultView(self):
        self.reportDefaultViewTemp()
