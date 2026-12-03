import pytest
from api.common.gms_dependency import *
import session

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configurationwizard_deployment_apply_dual_bridge_with_vlans
]
class TestConfigurationWizardDeploymentProfilesApplyDualBridgeWithVlans(unittest.TestCase):
    """
    sel-1281:Verify user can apply new deployment profiles to appliance - dual bridge with VLANs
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

    def test_DeploymentProfilesApplyDualBridgeWithVlans(self):
        self.curr_ip = self.app1['mgmt_addr']
        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.curr_ip:
                self.curr_nepk = app['nePk']

        prefix1 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        prefix2 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        prefix3 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        prefix4 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        ip1 = "%s.20/24" % prefix1
        nh1 = "%s.1" % prefix1
        ip2 = "%s.20/24" % prefix2
        nh2 = "%s.1" % prefix2
        ip3 = "%s.20/24" % prefix3
        nh3 = "%s.1" % prefix3
        ip4 = "%s.20/24" % prefix4
        nh4 = "%s.1" % prefix4

        time.sleep(60)
        self.step.genStep("Go to the Configuration Wizard-deployment profile page")
        self.tab_container = self.report.el['text title']
        self.report.be.button(ui_name=self.report.el['button def_continue'], section=self.report.el['text rcmd_cfg']).click(60)
        self.report.be.link(ui_name=self.report.el_appliance['link next'], section=self.tab_container).click(30)
        self.tab_wizard = self.report.el_appliance['text def_title']
        self.report.be.button(ui_name=self.report.el_deployment['button bridge'], section=self.tab_wizard).click(1)

        self.step.genStep("Configure some testing data.")
        lan_labels = list(self.rest.getLANLabels().keys())
        wan_labels = list(self.rest.getWANLabels().keys())
        bridge1_config = [[['lan0',random.choice(lan_labels),ip1,'',random.choice(wan_labels),'Allow All',True,'wan0',nh1],['lan0',random.choice(lan_labels),ip3,str(random.randint(1001,2000)),random.choice(wan_labels),'Allow All',False,'wan0',nh3]],
                          [['lan1',random.choice(lan_labels),ip2,'',random.choice(wan_labels),'Allow All',True,'wan1',nh2],['lan1',random.choice(lan_labels),ip4,str(random.randint(2001,3000)),random.choice(wan_labels),'Allow All',False,'wan1',nh4]]]
        if_shaper = [[random.randint(1,1000),random.randint(1,1000)],[random.randint(1,1000),random.randint(1,1000)],[random.randint(1,1000),random.randint(1,1000)],[random.randint(1,1000),random.randint(1,1000)]]
        self.report.configBridgeInterfaces(bridge1_config)
        self.report.configIfShaper(if_shaper)

        self.step.genStep("Get the data of route mode page")
        ui_data = self.report.getBridgeProfileUI()
        self.step.genInfo("ui_data====%s" %ui_data)

        self.step.genStep("Click the next to page 4 and click the button apply")
        self.report.be.link(ui_name=self.report.el_deployment['link next'], section=self.tab_container).click(3)
        self.report.be.link(ui_name=self.report.el_subnet['link next'], section=self.tab_container).click(3)
        self.report.be.link(ui_name=self.report.el_overlay['link apply'], section=self.tab_container).click(10)
        session.waitForAppliancesToReboot([self.spsession])
        self.spsession.close()
        time.sleep(120)

        self.step.genStep("Get the data from the rest of deployment")
        rest_data = self.report.parseDeploymentBridgeRest(getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK %self.curr_nepk))
        self.step.genInfo("rest_data====%s" %rest_data)
        assert_equal(ui_data,rest_data)
        assert_equal(bridge1_config,ui_data)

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

