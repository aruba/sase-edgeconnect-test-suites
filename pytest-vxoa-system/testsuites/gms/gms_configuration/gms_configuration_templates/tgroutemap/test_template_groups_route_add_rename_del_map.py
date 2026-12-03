import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgroutemap,
    pytest.mark.test_template_groups_route_add_rename_del_map
]
class TestTemplateGroupsRouteAddRenameDelMap(unittest.TestCase):
    """
    Verify add/rename/delete map function work properly--Route Map.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_TemplateGroupsRouteAddRenameDelMap(self):
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.el = self.tg.be.el['gms_templates_route_policies']
        self.tg.addTempGroup(self.groupname)
        temp = self.drive_data["templates"][7]
        self.step.genStep("Switch to '%s'." % temp)
        self.tg.switchTemplate(temp)
        #Add new Route Map
        map_name = genRandomChar("alphabet", 8)
        self.step.genStep("Add a Route Map(%s)." % map_name)
        self.tg.button(self.drive_data["buttons"][9], "click")
        self.tg.be.inputbox(ui_name=self.el['inputbox map_name'],ignore_hidden=True).set(map_name)
        self.tg.button(self.drive_data["buttons"][12], "click")
        self.tg.button(self.drive_data["buttons"][2], "click")
        Sel().refresh()
        assert_true(map_name in self.tg.getMapList())
        #Rename Route Map
        new_map_name = genRandomChar("alphabet", 8)
        self.step.genStep("Rename the Route Map as '%s'." % new_map_name)
        self.tg.button(self.drive_data["buttons"][11], "click")
        self.tg.be.inputbox(ui_name = self.el['inputbox rename_map_name'],ignore_hidden=True).set(new_map_name)
        self.tg.button(self.drive_data["buttons"][14], "click")
        time.sleep(2)
        self.tg.button(self.drive_data["buttons"][2], "click")
        Sel().refresh()
        assert_true(new_map_name in self.tg.getMapList())
        assert_false(map_name in self.tg.getMapList())
        #Delete Route Map
        self.step.genStep("Delete the Route Map(%s)." % new_map_name)
        self.tg.button(self.drive_data["buttons"][10], "click")
        self.tg.button(self.drive_data["buttons"][13], "click")
        time.sleep(2)
        self.tg.button(self.drive_data["buttons"][2], "click")
        Sel().refresh()
        assert_false(new_map_name in self.tg.getMapList())
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template groups.")
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
