import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_optimization_map,
    pytest.mark.test_template_groups_opt_add_rename_del_map
]
class TestTemplateGroupsOptAddRenameDelMap(unittest.TestCase):
    """
    Verify add/rename/delete map function work properly--Optimization Map.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_TemplateGroupsOptAddRenameDelMap(self):
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.el = self.tg.be.el['gms_templates_opt_policies']
        self.tg.addTempGroup(self.groupname)
        temp = self.drive_data["templates"][0]
        self.step.genStep("Switch to '%s'." % temp)
        self.tg.switchTemplate(temp)
        #Add new QoS Map
        map_name = genRandomChar("alphabet", 8)
        self.step.genStep("Add a Optimization Map(%s)." % map_name)
        self.tg.be.button(ui_name = self.el['button add_map']).click(1)
        self.tg.be.inputbox(ui_name = self.el['inputbox map_name']).set(map_name)
        self.tg.button(self.drive_data["buttons"][13], "click")  #click 'Add' button
        self.tg.button(self.drive_data["buttons"][2], "click")
        Sel().refresh()
        assert_true(map_name in self.tg.getMapList())
        #Rename QoS Map
        new_map_name = genRandomChar("alphabet", 8)
        self.step.genStep("Rename the Optimization Map as %s." % new_map_name)
        self.tg.be.button(ui_name = self.el['button rename_map']).click(1)
        self.tg.be.inputbox(ui_name = self.el['inputbox rename_map_name']).set(new_map_name)
        self.tg.button(self.drive_data["buttons"][14], "click")  #click 'Rename' button
        time.sleep(2)
        self.tg.button(self.drive_data["buttons"][2], "click")
        Sel().refresh()
        assert_true(new_map_name in self.tg.getMapList())
        assert_false(map_name in self.tg.getMapList())
        #Delete QoS Map
        self.step.genStep("Delete the Optimization Map(%s)." % map_name)
        self.tg.be.button(ui_name = self.el['button delete_map']).click(1)
        self.tg.button(self.drive_data["buttons"][15], "click")
        time.sleep(2)
        self.tg.button(self.drive_data["buttons"][2], "click")
        Sel().refresh()
        assert_false(map_name in self.tg.getMapList())
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the new template groups.")
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
