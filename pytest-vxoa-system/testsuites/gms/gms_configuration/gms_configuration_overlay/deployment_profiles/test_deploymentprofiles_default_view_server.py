import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_default_view_server,
    pytest.mark.sanity_test
]
class TestDeploymentProfilesDefaultViewServer(unittest.TestCase):
    """
    sel-916:Verify the default view of server profiles
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.report = DeploymentProfiles()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_DeploymentProfilesDefaultViewServer(self):
        self.report.addProfile(genRandomChar('alphabet', 8))
        tab_container = self.report.be.icon(attr=self.report.el['icon tab_content_container']).xpath
        self.report.be.button(ui_name=self.report.el['button server'], section=tab_container).click(1)
        self.step.genStep("Verify buttons and links status.")
        for key,val in list(self.report.be.dict_filter(self.report.el,['button router','button bridge','button server','text add','text rename','text delete']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=tab_container).is_displayed())
            if key == 'button server':
                self.step.genInfo("Verify '%s' is active." % val)
                assert_true(self.report.be.el['common_element']['icon active_status'] in self.report.be.button(ui_name=val, section=tab_container).loc.get_attribute('class'))
        mode_container = self.report.be.icon(attr=self.report.el['icon server_layout']).xpath
        self.step.genStep("Verify server elements.")
        for key,val in list(self.report.be.dict_filter(self.report.el,['text interface','text label','text bandwidth','text kbps']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=mode_container).is_displayed())
        self.step.genStep("Verify Bandwidth and Licensing elements.")
        for key,val in list(self.report.be.dict_filter(self.report.el,['bwlic_']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=mode_container).is_displayed())
        save_container = self.report.be.icon(attr=self.report.el['icon save_dialog']).xpath
        self.step.genStep("Verify Save Save As Cancel button")
        for key,val in list(self.report.be.dict_filter(self.report.el,['button save','button save_as','button cancel']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=save_container).is_displayed())
        
    def tearDown(self):
        try:
            self.report.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

