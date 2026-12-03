import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configurationwizard_deployment_new_deployment_profile
]
class TestConfigurationWizardDeploymentProfilesNewDeploymentProfile(unittest.TestCase):
    """
    sel-1279:Create a deployment profile and verify it is displayed correctly
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.app2 = ApMgmGlobals.getOtherAppliance()
        assert_true(Login().login())
        self.dp = DeploymentProfiles()
        self.rest = GmsRest()
        self.tree = DynaTree()
        self.tree.select("%s (%s)" % (self.app2['mgmt_addr'], self.app2['name'].upper()))
        self.report = ConfigurationWizard()
        self.menu = Menu()

    def test_DeploymentProfilesNewDeploymentProfile(self):
        self.curr_ip = self.app2['mgmt_addr']

        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.curr_ip:
                self.curr_nepk = app['nePk']

        self.step.genStep("Go to the deployment profile, and create a new deployment profile, and then configurate some data")
        self.menu.open(self.dp.menu_nav[0],self.dp.menu_nav[1])
        time.sleep(3)
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a deployment profile %s, setting some testing data" % name1)
        tab_container = self.dp.be.icon(attr=self.dp.el['icon tab_content_container']).xpath
        self.dp.addProfile(name1)

        lan_labels = list(self.rest.getLANLabels().keys())
        wan_labels = list(self.rest.getWANLabels().keys())
        ran_lan = random.choice(lan_labels)
        ran_wan = random.choice(wan_labels)
        bridge1_config = [[['lan0',ran_lan ,'',ran_wan,'Allow All',True,'wan0']]]
        exp_dep_data = [[['lan0',ran_lan ,'','',ran_wan,'Allow All',True,'wan0','']]]

        self.dp.be.button(ui_name=self.dp.el['button bridge'], section=tab_container).click(3)
        self.dp.configBridgeProfile(bridge1_config)
        self.step.genStep("Click Save button")
        self.button_section = self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath
        self.dp.be.button(ui_name=self.dp.el['button save'], section=self.button_section).click(1)
        self.dp.waitWaitingDialogInvisiable()

        self.step.genStep("Go to the Configuration Wizard-deployment profile page")
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        time.sleep(30)
        self.tab_container = self.report.el['text title']
        self.report.be.link(ui_name=self.report.el_appliance['link next'], section=self.tab_container).click(30)

        self.step.genStep("Select the new deployment profile in Configuration Wizard")
        self.report.be.select(ui_name=self.report.el_deployment['select profile_name'], section=self.tab_container,ignore_hidden=True).set(name1)
        self.report.be.button(ui_name=self.report.el_deployment['button bridge'], section=self.tab_container).click(1)

        self.step.genStep("Get the data of route mode page")
        ui_data = self.report.getBridgeProfileUI()
        self.step.genInfo("ui_data====%s" %ui_data)

        self.step.genStep("Get the data from the rest of deployment")
        rest_data = self.rest.getDeploymentProfiles(name1)
        self.step.genInfo("rest_data====%s" %rest_data)

        self.step.genStep("Verify the data from Configuration Wizard-deployment profile is equals to the deployment profile")
        assert_equal(exp_dep_data,ui_data)
        assert_equal(bridge1_config,rest_data)
        
    def tearDown(self):
        try:
            self.step.genStep("Close the page of Configuration Wizard-deployment profile")
            self.report.be.button(ui_name=self.report.el_deployment['button close'],section=self.tab_container).click()

            self.step.genStep("Delete the testing data of deployment profile")
            self.menu.open(self.dp.menu_nav[0],self.dp.menu_nav[1])
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

