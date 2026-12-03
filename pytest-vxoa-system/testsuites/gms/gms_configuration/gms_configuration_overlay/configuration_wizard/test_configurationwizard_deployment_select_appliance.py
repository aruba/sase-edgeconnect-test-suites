import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configurationwizard_deployment_select_appliance
]
class TestConfigurationWizardDeploymentProfilesSelectAppliance(unittest.TestCase):
    """
    sel-1278:Verify the current configuration displayed matches with the appliance
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.app2 = ApMgmGlobals.getOtherAppliance()
        assert_true(Login().login())
        self.dep = DeploymentProfiles()
        self.rest = GmsRest()
        self.tree = DynaTree()
        self.tree.select("%s (%s)" % (self.app2['mgmt_addr'], self.app2['name'].upper()))
        self.report = ConfigurationWizard()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])

    def test_DeploymentProfilesSelectAppliance(self):
        self.curr_ip = self.app2['mgmt_addr']

        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.curr_ip:
                self.curr_nepk = app['nePk']

        time.sleep(30)
        self.step.genStep("Go to the Configuration Wizard-deployment profile page")
        self.tab_container = self.report.el['text title']
        self.report.be.button(ui_name=self.report.el['button def_continue'], section=self.report.el['text rcmd_cfg']).click(60)
        self.report.be.link(ui_name=self.report.el_appliance['link next'], section=self.tab_container).click(30)
        self.tab_wizard = self.report.el_appliance['text def_title']
        self.report.be.button(ui_name=self.report.el_deployment['button bridge'], section=self.tab_wizard).click(1)

        self.step.genStep("Get the data of route mode page")
        ui_data = self.report.getBridgeProfileUI()
        self.step.genInfo("ui_data====%s" %ui_data)

        self.step.genStep("Get the data from the rest of deployment")
        rest_data = self.report.parseDeploymentBridgeRest(getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK %self.curr_nepk))
        self.step.genInfo("rest_data====%s" %rest_data)
        assert_equal(ui_data,rest_data)
        
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.report.el_deployment['button close'],section=self.tab_container).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

