import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.deploymenttab,
    pytest.mark.test_deploymenttab_details_default_view,
    pytest.mark.sanity_test
]
class TestDeploymentTabDetailsDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of deployment-details Report
    author: llei
    """
    def init(self):
        self.report = DeploymentTab(False)
        self.tab = TabNav()
        self.exp_btn_status = {self.report.el['button def_export']:True,self.report.el['button def_refresh']:True}
        
    def before(self):
        self.step.genStep('Click on button "%s" to change view.' % self.report.el['button def_details'])
        self.report.be.button(ui_name=self.report.el['button def_details']).click(1)
        self.step.genStep("Verify '%s' view is selected." % self.report.el['button def_details'])
        assert_true(self.report.be.el['common_element']['icon active_status'] in self.report.be.button(ui_name=self.report.el['button def_details']).loc.get_attribute('class'))
    
    def after(self):
        self.step.genStep("Click the link 'Edit Deployment Profiles', verify the page will go to 'Deployment Profiles'.")
        self.report.be.text(ui_name=self.report.el['text def_edit_deployment_profiles']).click(1)
        now_tab = self.tab.activeTab()
        assert_true(self.report.el['text deployment_profiles'] in now_tab)
            
    def test_deploymentTabdetailsDefaultView(self):
        self.reportDefaultViewTemp()
