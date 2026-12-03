import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configurationwizard_deployment_bridge_validation
]
class TestConfigurationWizardDeploymentBridgeValidation(unittest.TestCase):
    """
    sel-1287:UI Validation in Deployment Profile Page
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.app1 = ApMgmGlobals.getAppliance()
        assert_true(Login().login())
        self.tree = DynaTree()
        self.tree.select("%s (%s)" % (self.app1['mgmt_addr'], self.app1['name'].upper()))
        self.report = ConfigurationWizard()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_DeploymentValidation(self):
        self.curr_ip = self.app1['mgmt_addr']
        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.curr_ip:
                self.curr_nepk = app['nePk']

        self.step.genStep("Go to the Configuration Wizard-deployment profile page")
        self.tab_container = self.report.el['text title']
        self.tab_wizard = self.report.el_appliance['text def_title']

        self.report.be.button(ui_name=self.report.el['button def_continue'], section=self.report.el['text rcmd_cfg']).click(120)
        self.report.be.link(ui_name=self.report.el_appliance['link next'], section=self.tab_container).click(30)
        self.report.be.button(ui_name=self.report.el_deployment['button bridge'], section=self.tab_wizard).click(1)

        msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'], comment='Global Message')
        sec = self.report.be.icon(attr=self.report.el_deployment['icon bridge_layout']).xpath

        self.step.genStep("Get original configuration from rest")
        orig_dict = applianceGet(RestURL.DEPLOYMENT)
        max_bandwidth = orig_dict['scalars']['maxWanBandwidth']
        orig_config = self.report.parseDeploymentBridgeRest(getGmsRestSession(GmsRestURL.DEPLOYMENT_NEPK %self.curr_nepk))
        prefix1 = "%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        ip1 = "%s.10/24" % prefix1
        ip2 = "%s.20/24" % prefix1
        vlan1 = str(random.randint(1,4094))
        nh1 = "%s.10" % prefix1
        nh2 = "%s.1" % prefix1
        self.report.configIfShaper([max_bandwidth])

        self.step.genStep("Input some invalid values to IP Address")
        for neg in negValue("number", [0,255], True):
            self.step.genInfo("Negative value: %s" % neg)
            self.report.configBridgeInterfaces([[[None,None,neg,None,None,None,None,None,None]]])
            assert_true(msg_bar.is_displayed())
        self.report.configBridgeInterfaces([[[None,None,orig_config[0][0][2],None,None,None,None,None,None]]])
        
        self.step.genStep("Input some invalid values to VLAN")
        for neg in negValue("number", [1,4094], True):
            self.step.genInfo("Negative value: %s" % neg)
            self.report.configBridgeInterfaces([[[None,None,None,neg,None,None,None,None,None]]])
            msg = self.report.el_deployment['text invalid_vlan_range_msg']
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, msg)
        self.report.configBridgeInterfaces([[[None,None,None,orig_config[0][0][3],None,None,None,None,None]]])
        
        self.step.genStep("Input some invalid values to WAN Next Hop")
        for neg in negValue("number", [0,255], True):
            self.step.genInfo("Negative value: %s" % neg)
            self.report.configBridgeInterfaces([[[None,None,None,None,None,None,None,None,neg]]])
            assert_true(msg_bar.is_displayed())
        self.report.configBridgeInterfaces([[[None,None,None,None,None,None,None,None,orig_config[0][0][8]]]])

        self.step.genStep("Input some invalid values to Max Bandwidth")
        for neg in negValue("number", [1,max_bandwidth], True):
            self.step.genInfo("Negative value: %s" % neg)
            self.report.be.inputbox(ui_name=self.report.el_deployment['inputbox bwlic_ob'],ignore_hidden=True,section=sec).set(neg)
            self.report.be.link(ui_name=self.report.el_deployment['link next'], section=self.tab_container).click(3)
            if isinstance(neg, str):
                msg = self.report.el_deployment['text invalid_bw_char_msg']
            else:
                self.report.waitWaitingDialogInvisiable()
                msg = self.report.el_deployment['text invalid_bw_range_msg'] % max_bandwidth if neg > 0 else self.report.el_deployment['text invalid_bw_range_msg2']
            assert_true(msg_bar.is_displayed())
            assert_equal(msg_bar.text, msg)
        self.report.be.inputbox(ui_name=self.report.el_deployment['inputbox bwlic_ob'],ignore_hidden=True,section=sec).set(max_bandwidth)

        self.step.genStep("Input the same IPs to two interfaces")
        self.report.configBridgeInterfaces([[[None,None,ip1,None,None,None,None,None,nh2],[None,None,ip1,None,None,None,None,None,nh2]]])
        self.report.configIfShaper([max_bandwidth/2,max_bandwidth/2])
        self.report.be.link(ui_name=self.report.el_deployment['link next'], section=self.tab_container).click(3)
        self.report.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.el_deployment['text invalid_dup_appip'] % nh1)
        
        self.step.genStep("Input the same IPs to Interface and WAN Next-hop")
        self.report.configBridgeInterfaces([[[None,None,ip1,None,None,None,None,None,nh1]]])
        self.report.be.link(ui_name=self.report.el_deployment['link next'], section=self.tab_container).click(3)
        self.report.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.el_deployment['text invalid_appip_wannh'] % nh1)

        self.step.genStep("Input IP Address and WAN next-hop that are not in the same subnet")
        self.report.configBridgeInterfaces([[[None,None,orig_config[0][0][2],None,None,None,None,None,nh1]]])
        self.report.be.link(ui_name=self.report.el_deployment['link next'], section=self.tab_container).click(3)
        self.report.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.el_deployment['text invalid_wan_nexthop'] % (orig_config[0][0][2], nh1))
        
        self.step.genStep("Add a new vlan with the same subnet")
        self.report.configBridgeInterfaces([[[None,None,ip1,'',None,None,None,None,nh2],[None,None,ip1,vlan1,None,None,None,None,nh2]]])
        self.report.configIfShaper([max_bandwidth/2,max_bandwidth/2])
        self.report.be.link(ui_name=self.report.el_deployment['link next'], section=self.tab_container).click(3)
        self.report.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.el_deployment['text invalid_same_subnets'] % (nh1, nh1))
        
        self.step.genStep("Input 2 IPs with the same vlans")
        self.report.configBridgeInterfaces([[[None,None,orig_config[0][0][2],vlan1,None,None,None,None,orig_config[0][0][8]],[None,None,ip1,vlan1,None,None,None,None,nh2]]])
        self.report.configIfShaper([max_bandwidth/2,max_bandwidth/2])
        self.report.be.link(ui_name=self.report.el_deployment['link next'], section=self.tab_container).click(3)
        self.report.waitWaitingDialogInvisiable()
        assert_true(msg_bar.is_displayed())
        assert_equal(msg_bar.text, self.report.el_deployment['text invalid_vlan_unique'] % vlan1)

        
    def tearDown(self):
        try:
            self.step.genStep("Close the page of Configuration Wizard-deployment profile")
            self.report.be.button(ui_name=self.report.el_deployment['button close'],section=self.report.el['section app_wizard']).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
