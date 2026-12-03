import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_acl_update,
    pytest.mark.sanity_test
]
class TestBusinessIntentOverlaysAclUpdate(unittest.TestCase):
    """
    Verify data 'Use ACL to Match Traffic' come from Template-Access Lists
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.tg = TemplateGroups()
        self.gms_menu = Menu()
        self.report = BusinessIntentOverlaysTab()
        
    def test_businessIntentOverlaysAclUpdate(self):
        self.gms_menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg.addTempGroup(self.groupname)
        el = self.tg.be.el['gms_template_acls']
        
        self.temp = self.tg.el['link tn_acls']
        self.step.genStep("Switch to '%s'." % self.temp)
        self.tg.switchTemplate(self.temp)

        self.step.genStep('Add an ACL and click Save')
        name = genRandomChar('alphabet', 8)
        self.tg.be.button(ui_name=el['button add_acl']).click(2)
        self.tg.be.inputbox(ui_name=el['inputbox acl_name'], ignore_hidden=True, section=el['section create_acl']).set(name)
        self.tg.be.button(ui_name=el['button add'], section=el['section create_acl']).click(2)
        tg_acl_list = self.tg.be.select(section=self.tg.be.icon(attr=self.report.tl['icon temp_cont']).xpath).options
        self.tg.be.button(ui_name=self.report.tl['button save'],section=self.tg.be.icon(attr=self.report.tl['icon temp_control_panel'],comment='Template control panel').xpath).click(1)
        
        time.sleep(30)
        
        self.step.genStep('Open the page Business Intent Overlays directly.')
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.step.genStep("Get the list of 'Use ACL to Match Traffic'.")
        self.report.be.select(ui_name=self.report.el['select def_match_traffic'], section=self.report.el['text def_match_traffic']).set(self.drive_data['match_traffic'][0])
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).click()
        overlays_acl_list_1 = self.report.be.icon(attr=self.report.el['icon match_traffic']).text
        overlays_acl_list = overlays_acl_list_1.split('\n')
        
        self.step.genStep("Verify the ACL list on 'business Intent Overlays' come from template")
        assert_equal(sorted(tg_acl_list),sorted(overlays_acl_list))
        
    def tearDown(self):
        try:
            self.gms_menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
            time.sleep(3)
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
