import pytest
from api.common.gms_dependency import *
import session

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configurationwizard_deployment_apply_inline_router_dhcp_server
]
class TestConfigurationWizardDeploymentProfilesApplyInlineRouterDhcpServer(unittest.TestCase):
    """
    sel-1283:Verify user can apply new deployment profiles to appliance - inline router with DHCP server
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

    def test_DeploymentProfilesApplyInlineRouterDhcpServer(self):
        self.curr_ip = self.app1['mgmt_addr']
        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.curr_ip:
                self.curr_nepk = app['nePk']

        prefix1 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        prefix2 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        ip1 = "%s.20/24" % prefix1
        nh1 = "%s.1" % prefix1
        ip2 = "%s.20/24" % prefix2
        nh2 = "%s.1" % prefix2

        time.sleep(60)
        self.step.genStep("Go to the Configuration Wizard-deployment profile page")
        self.tab_container = self.report.el['text title']
        self.tab_wizard = self.report.el_appliance['text def_title']
        self.report.be.button(ui_name=self.report.el['button def_continue'], section=self.report.el['text rcmd_cfg']).click(60)
        self.report.be.link(ui_name=self.report.el_appliance['link next'], section=self.tab_container).click(30)
        self.report.be.button(ui_name=self.report.el_deployment['button router'], section=self.tab_wizard).click(3)

        self.step.genStep("Configure some testing data.")
        lan_labels = list(self.rest.getLANLabels().keys())
        wan_labels = list(self.rest.getWANLabels().keys())
        route_config = [[['lan0',ip1,'',nh1,random.choice(lan_labels)]],[['wan0',ip2,'',nh2,random.choice(wan_labels),'Harden',False]]]
        self.report.configRouterInterfaces(route_config)
        if_shaper1 = [[random.randint(1,1000),random.randint(1,1000)]]
        self.report.configIfShaper(if_shaper1)

        self.step.genStep("Get the data of route mode page")
        ui_data = self.report.getRouterProfileUI()
        self.step.genInfo("ui_data====%s" %ui_data)

        self.step.genStep("Go to DHCP Settings")
        self.report.be.icon(attr=self.report.el_deployment["icon dhcp_server_icon"],ignore_hidden=True).click(1)

        self.step.genStep("Select Dhcp Relay")
        self.report.be.radiobutton(ui_name=self.report.el_deployment['radiobutton ds_dhcp_relay'],ignore_hidden=True, section=self.report.el_deployment['text ds_dhcp_settings']).click(1)
        mode_ui='relay'

        self.step.genStep("Change setting")
        ip_list = genIpAddr(1)
        destination_dhcp_server = ip_list[0]
        self.report.be.textarea(ui_name=self.report.el_deployment['textarea ds_destination_dhcp_server'],ignore_hidden=True, section=self.report.el_deployment['text ds_dhcp_settings']).set(destination_dhcp_server)

        ran_list =[True,False]
        opt82_ui = random.choice(ran_list)
        self.report.be.checkbox(ui_name=self.report.el_deployment['checkbox ds_enable_option_82'], section=self.report.el_deployment['text ds_dhcp_settings']).set(opt82_ui)

        ran_list = self.report.be.select(ui_name=self.report.el_deployment['select ds_option_82_policy'], ignore_hidden=True, section=self.report.el_deployment['text ds_dhcp_settings']).options
        opt82Policy_ui = random.choice(ran_list)
        self.report.be.select(ui_name=self.report.el_deployment['select ds_option_82_policy'], ignore_hidden=True, section=self.report.el_deployment['text ds_dhcp_settings']).set(opt82Policy_ui)

        self.step.genStep("Click the 'ok' button")
        self.report.be.button(ui_name=self.report.el_deployment["button ds_ok"], section=self.report.el_deployment['text ds_dhcp_settings']).click(2)

        self.step.genStep("Click the next to page 4 and click the button apply")
        self.report.be.link(ui_name=self.report.el_deployment['link next'], section=self.tab_container).click(3)
        self.report.be.link(ui_name=self.report.el_subnet['link next'], section=self.tab_container).click(3)
        self.report.be.link(ui_name=self.report.el_overlay['link apply'], section=self.tab_container).click(30)
        session.waitForAppliancesToReboot([self.spsession])
        self.spsession.close()
        time.sleep(120)

        self.step.genStep("Get the data from the rest of deployment")
        deployment_rest = getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK %self.curr_nepk)
        rest_data = self.report.parseRouterRest(deployment_rest)
        self.step.genInfo("rest_data====%s" %rest_data)
        assert_equal(ui_data,rest_data)
        assert_equal(route_config,ui_data)

        self.step.genStep("Get the data from the rest of DHCP")
        dhcp_rest_data = self.report.parseRouterDHCPSettingsRestDhcpRelay(deployment_rest)
        assert_equal(dhcp_rest_data[0][0], mode_ui)
        assert_equal(dhcp_rest_data[0][1], [destination_dhcp_server])
        assert_equal(dhcp_rest_data[0][2], opt82_ui)
        assert_equal(dhcp_rest_data[0][3], opt82Policy_ui)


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
