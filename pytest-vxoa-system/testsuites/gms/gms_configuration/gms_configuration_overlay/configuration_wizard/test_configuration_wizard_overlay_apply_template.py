import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configuration_wizard_overlay_apply_template
]
class TestConfigurationWizardOverlayApplyTemplate(unittest.TestCase):
    """
    sel-1295:Verify user can apply template configurations
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.tree = DynaTree()
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.report = ConfigurationWizard()
        self.tg = TemplateGroups()
        self.bn_el = self.tg.be.el["gms_templates_banners"]
        self.msg1 = genRandomChar("alphabet", 8)
        self.msg2 = genRandomChar("alphabet", 8)
        
    def test_ConfigurationWizardOverlayApplyTemplate(self):
        self.step.genStep("select one appliance")
        self.tree.select(self.appliance_1)
        self.step.genStep("Delete the template groups.")
        self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.tg.delTempGroup()
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        
        self.tg.switchTemplate(self.tg.el["link tn_banners"])
        self.step.genStep("Switch to and select '%s' template" % self.tg.el["link tn_banners"])
        self.tg.selectTemplates(self.tg.el["link tn_banners"])
        
        self.step.genStep("Configure new banners")
        self.tg.be.textarea(ui_name=self.bn_el["textarea login_msg"], section=self.tg.be.icon(attr=self.bn_el["icon input_section"]).loc).set(self.msg1)
        self.tg.be.textarea(ui_name=self.bn_el["textarea day_msg"], section=self.tg.be.icon(attr=self.bn_el["icon input_section"]).loc).set(self.msg2)
        self.tg.be.button(ui_name=self.tg.el['button save'],section=self.tg.be.icon(attr=self.tg.el['icon temp_control_panel'],comment='Template control panel').xpath).click(1)
        time.sleep(10)
        
        self.step.genStep("open the configuration wizard and click continue to open the basic configuration page")
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_configuration_wizard'])
        self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.report.be.icon(attr=self.report.el['icon whole_page']).xpath).click(1)
        time.sleep(25)
        get_section = self.report.be.icon(attr=self.report.el_overlay['icon whole_page'],ignore_hidden=True).xpath     
     
        for i in range(3):
            self.report.be.link(ui_name=self.report.el_subnet['link next'],section=get_section).click(1)
            
        assert_true(self.groupname in self.report.be.icon(attr=self.report.el_overlay["icon overlay"],ignore_hidden=True).text)
        self.report.be.checkbox(ui_name="%s" % self.groupname,section=get_section,num=2).set(True)
        self.report.be.link(ui_name=self.report.el_overlay['link apply'],section=get_section).click(1)
        time.sleep(10)
        self.report.be.icon(attr=self.report.el_overlay['icon close'],section=get_section).click(1)
        
        rest_result = applianceGet(RestURL.BANNERS, other_app = 'no')
        assert_equal(self.msg1,rest_result["issue"])
        assert_equal(self.msg2,rest_result["motd"])

    def tearDown(self):
        try:
            self.step.genStep("Delete the new template groups.")
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()    
        
