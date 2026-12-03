import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_default_view_noprofile
]
class TestDeploymentProfilesDefaultViewNoProfile(unittest.TestCase):
    """
    sel-877:Verify the default view of 'Deployment Profiles' (No profile)
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = DeploymentProfiles()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_DeploymentProfilesDefaultViewNoProfile(self):
        self.report.delProfile()
        
        self.step.genStep("Verify the title is '%s'." % self.report.el['text title'])
        assert_equal(self.report.be.icon(attr=self.report.el['icon title'],comment='Title', ignore_hidden=True).text,self.report.el['text title'])
        
        common_el = self.report.be.el['common_element']
        tab_container = self.report.be.icon(attr=self.report.el['icon tab_content_container']).xpath
        self.step.genStep("Verify the help link(%s) and help content are displayed." % common_el['text help'])
        assert_true(self.report.be.text(ui_name=common_el['text help'], section=tab_container).is_displayed())
        
        self.step.genInfo("Click the help link, and check the help content is displayed.")
        self.report.be.text(ui_name=common_el['text help'], section=tab_container).click()
        assert_true(self.report.be.icon(attr=common_el['icon help_content'],comment='Help content', section=tab_container).is_displayed())
        
        self.step.genInfo("Click the help link, and check the help content is disappeared.")
        self.report.be.text(ui_name=common_el['text help'], section=tab_container).click()
        assert_false(self.report.be.icon(attr=common_el['icon help_content'],comment='Help content', section=tab_container).is_displayed())
        
        self.step.genStep("Verify all elements are displayed.")
        for key,val in list(self.report.be.dict_filter(self.report.el,['def_', 'text add']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(self.report.be.auto_detect(element_type=key, ui_name=val, section=tab_container).is_displayed())
        
        self.step.genStep("Verify %s default option." % self.report.el['select def_profile_name'])
        assert_equal(self.report.be.select(ui_name=self.report.el['select def_profile_name'], section=tab_container).value, self.drive_data['no_profile'][0])
        
        self.step.genStep("Click '%s' link." % self.report.el['link def_view_deployment'])
        self.report.be.link(ui_name=self.report.el['link def_view_deployment'], section=tab_container).click(10)
        deploymenttab = DeploymentTab()
        assert_equal(TabNav().activeTab(), deploymenttab.menu_nav[1])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

