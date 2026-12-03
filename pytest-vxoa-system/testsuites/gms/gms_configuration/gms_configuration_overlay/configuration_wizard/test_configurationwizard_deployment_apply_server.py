import pytest
from api.common.gms_dependency import *
import session

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configurationwizard_deployment_apply_server
]
class TestConfigurationWizardDeploymentProfilesApplyServer(unittest.TestCase):
    """
    sel-1286:Verify user can apply new deployment profiles to appliance - server mode
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.app1 = ApMgmGlobals.getAppliance()
        self.spsession = ApplianceSession(self.app1)
        self.org_rest = applianceGet(RestURL.DEPLOYMENT)
        assert_true(Login().login())
        self.dep = DeploymentProfiles()
        self.rest = GmsRest()
        self.tree = DynaTree()
        self.tree.select("%s (%s)" % (self.app1['mgmt_addr'], self.app1['name'].upper()))
        self.report = ConfigurationWizard()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])

    def test_DeploymentProfilesApplyServer(self):
        self.curr_ip = self.app1['mgmt_addr']
        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.curr_ip:
                self.curr_nepk = app['nePk']

        prefix1 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        ip1 = "%s.20/24" % prefix1
        nh1 = "%s.1" % prefix1

        time.sleep(80)
        self.step.genStep("Go to the Configuration Wizard-deployment profile page")
        self.tab_container = self.report.el['text title']
        self.tab_wizard = self.report.el_appliance['text def_title']

        self.report.be.button(ui_name=self.report.el['button def_continue'], section=self.report.el['text rcmd_cfg']).click(120)
        self.report.be.link(ui_name=self.report.el_appliance['link next'], section=self.tab_container).click(30)
        self.report.be.button(ui_name=self.report.el_deployment['button server'], section=self.tab_wizard).click(1)

        self.step.genStep("Configure a server profile without NAT")
        #Entries: [label,ifbw(nat)]
        wan_labels = list(self.rest.getWANLabels().keys())
        server1_config = [random.choice(wan_labels),random.randint(1,1000),random.randint(1,1000)]
        self.report.configServerProfileUI(server1_config)
        total_ob = str(random.randint(3000,4000))
        total_ib = str(random.randint(3000,4000))
        mode_container = self.report.be.icon(attr=self.report.el_deployment['icon server_layout']).xpath
        self.report.be.checkbox(ui_name=self.report.el_deployment['checkbox bwlic_en_ib'], section=mode_container).set(True)
        self.report.be.inputbox(ui_name=self.report.el_deployment['inputbox bwlic_ob'], section=mode_container).set(total_ob)
        self.report.be.inputbox(ui_name=self.report.el_deployment['inputbox bwlic_ib'], section=mode_container, num=2).set(total_ib)


        self.step.genStep("Get the data of route mode page")
        ui_data = self.report.getServerProfileUI()
        self.step.genInfo("ui_data====%s" %ui_data)

        self.step.genStep("Click the next to page 4 and click the button apply")
        self.report.be.link(ui_name=self.report.el_deployment['link next'], section=self.tab_container).click(3)
        self.report.be.link(ui_name=self.report.el_subnet['link next'], section=self.tab_container).click(3)
        self.report.be.link(ui_name=self.report.el_overlay['link apply'], section=self.tab_container).click(30)
        session.waitForAppliancesToReboot([self.spsession])
        self.spsession.close()
        time.sleep(120)

        self.step.genStep("Get the data from the rest of deployment")
        profile_rest = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK %self.curr_nepk)
        rest_data = self.report.parseDeploymentServerRest(profile_rest)
        self.step.genInfo("rest_data====%s" %rest_data)
        assert_equal(ui_data,rest_data[0])
        assert_equal(server1_config,ui_data)

        assert_equal(True, profile_rest['sysConfig']['maxInBWEnabled'])
        assert_equal(total_ob, str(profile_rest['sysConfig']['maxBW']))
        assert_equal(total_ib, str(profile_rest['sysConfig']['maxInBW']))

    def tearDown(self):
        try:
            self.step.genStep("Close the page of Configuration Wizard-deployment profile")
            self.report.be.button(ui_name=self.report.el_deployment['button close'],section=self.report.el['section app_wizard']).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            self.step.genStep("restored the testing data")
            spsession = ApplianceSession(self.app1)
            appliancePost(RestURL.DEPLOYMENT, {'sysConfig':self.org_rest['sysConfig'], 'modeIfs':self.org_rest['modeIfs'], 'dpRoutes':self.org_rest['dpRoutes']})
            rebootApp(spsession, wait_time=1)
            spsession.close()

