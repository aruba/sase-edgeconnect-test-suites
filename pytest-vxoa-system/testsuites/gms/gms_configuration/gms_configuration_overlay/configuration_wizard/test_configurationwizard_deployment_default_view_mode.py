import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configurationwizard_deployment_default_view_mode
]
class TestConfigurationWizardDeploymentProfilesDefaultViewMode(unittest.TestCase):
    """
    sel-1277:Verify the default view of deployment profile page
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.app2 = ApMgmGlobals.getOtherAppliance()
        assert_true(Login().login())
        self.tree = DynaTree()
        self.tree.select("%s (%s)" % (self.app2['mgmt_addr'], self.app2['name'].upper()))
        self.report = ConfigurationWizard()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])


    def test_DeploymentProfilesDefaultViewMode(self):
        time.sleep(30)
        self.step.genStep("Go to the Configuration Wizard-deployment profile page")
        self.report.be.button(ui_name=self.report.el['button def_continue'], section=self.report.el['text rcmd_cfg']).click(60)
        self.tab_container = self.report.el['text title']
        self.report.be.link(ui_name=self.report.el_appliance['link next'], section=self.tab_container).click(30)

        self.step.genStep("Verify the default view of deployment profile Bridge mode")
        self.report.be.button(ui_name=self.report.el_deployment['button bridge'], section=self.tab_container).click(1)

        self.step.genStep("Verify buttons and links status.")
        for key,val in list(self.report.be.dict_filter(self.report.el_deployment,['button router','button bridge','button server']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=self.tab_container).is_displayed())
            if key == 'button bridge':
                self.step.genInfo("Verify '%s' is active." % val)
                assert_true(self.report.be.el['common_element']['icon active_status'] in self.report.be.button(ui_name=val, section=self.tab_container).loc.get_attribute('class'))
        bdg_opt_container = self.report.be.icon(attr=self.report.el_deployment['icon bridge_options']).xpath


        self.step.genStep("Verify bridge options.")
        for key,val in list(self.report.be.dict_filter(self.report.el_deployment,['checkbox bdg_']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=bdg_opt_container).is_displayed())
        mode_container = self.report.be.icon(attr=self.report.el_deployment['icon bridge_layout']).xpath

        self.step.genStep("Verify bridge elements.")
        for key,val in list(self.report.be.dict_filter(self.report.el_deployment,['text interface','text label','text vlan','text bandwidth','text kbps','text +ip_addr','text +bridge_interface']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=mode_container).is_displayed())

        self.step.genStep("Verify Bandwidth and Licensing elements.")
        for key,val in list(self.report.be.dict_filter(self.report.el_deployment,['bwlic_']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=mode_container).is_displayed())

        self.step.genStep("Verify the default view of deployment profile Router mode")
        self.report.be.button(ui_name=self.report.el_deployment['button router'], section=self.tab_container).click(10)
        self.step.genStep("Verify buttons and links status.")
        for key,val in list(self.report.be.dict_filter(self.report.el_deployment,['button router','button bridge','button server']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=self.tab_container).is_displayed())
            if key == 'button router':
                self.step.genInfo("Verify '%s' is active." % val)
                assert_true(self.report.be.el['common_element']['icon active_status'] in self.report.be.button(ui_name=val, section=self.tab_container).loc.get_attribute('class'))
        mode_container = self.report.be.icon(attr=self.report.el_deployment['icon router_layout']).xpath

        self.report.be.text(ui_name=self.report.el_deployment['text add'], section=self.report.be.icon(attr=self.report.el_deployment['icon lan_dialog']).xpath, axes="following-sibling",ignore_hidden=True).click(2)
        self.report.be.text(ui_name=self.report.el_deployment['text add'], section=self.report.be.icon(attr=self.report.el_deployment['icon wan_dialog']).xpath, axes="following-sibling",ignore_hidden=True).click(2)

        self.step.genStep("Verify router elements.")
        for key,val in list(self.report.be.dict_filter(self.report.el_deployment,['text lan_inf','text wan_inf','text interface','text label','text vlan','text ipmask','text bandwidth','text kbps','text +ip_addr','text add']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=mode_container).is_displayed())
        self.step.genStep("Verify Bandwidth and Licensing elements.")
        for key,val in list(self.report.be.dict_filter(self.report.el_deployment,['bwlic_']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=mode_container).is_displayed())

        self.step.genStep("Verify the default view of deployment profile Server mode")
        self.report.be.button(ui_name=self.report.el_deployment['button server'], section=self.tab_container).click(1)
        self.step.genStep("Verify buttons and links status.")
        for key,val in list(self.report.be.dict_filter(self.report.el_deployment,['button router','button bridge','button server']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=self.tab_container).is_displayed())
            if key == 'button server':
                self.step.genInfo("Verify '%s' is active." % val)
                assert_true(self.report.be.el['common_element']['icon active_status'] in self.report.be.button(ui_name=val, section=self.tab_container).loc.get_attribute('class'))
        mode_container = self.report.be.icon(attr=self.report.el_deployment['icon server_layout']).xpath
        self.step.genStep("Verify server elements.")
        for key,val in list(self.report.be.dict_filter(self.report.el_deployment,['text interface','text label','text bandwidth','text kbps']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=mode_container).is_displayed())
        self.step.genStep("Verify Bandwidth and Licensing elements.")
        for key,val in list(self.report.be.dict_filter(self.report.el_deployment,['bwlic_']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=mode_container).is_displayed())

        
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.report.el_deployment['button close'],section=self.tab_container).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

