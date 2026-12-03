import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgqosmap,
    pytest.mark.test_template_groups_qos_add_rename_del_map
]
class TestTemplateGroupsQosAddRenameDelMap(unittest.TestCase):
    """
    Verify add/rename/delete map function work properly--QoS Map.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.bt_new_group = self.drive_data["buttons"][0]
        self.bt_delete = self.drive_data["buttons"][13]
        self.bt_save = self.drive_data["buttons"][2]
        self.bt_del_group = self.drive_data["buttons"][1]
        self.bt_apply_templates = self.drive_data["buttons"][5]
        self.bt_add_rule = self.drive_data["buttons"][7]
        
    def test_TemplateGroupsQosAddRenameDelMap(self):
        self.groupname = genRandomChar("alphabet", 8)
        self.step.genStep("Create a new template group(%s)." % self.groupname)
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.el = self.tg.be.el['gms_templates_qos_policies']
        self.tg.addTempGroup(self.groupname)
        temp = self.drive_data["templates"][6]
        self.step.genStep("Switch to '%s'." % temp)
        self.tg.switchTemplate(temp)
        
        #Add new QoS Map
        map_name = genRandomChar("alphabet", 8)
        self.step.genStep("Add a QoS Map(%s)." % map_name)
        self.tg.button(self.drive_data["buttons"][9], "click")
        self.tg.be.inputbox(ui_name = self.el['inputbox map_name'],ignore_hidden=True).set(map_name)
        self.tg.button(self.drive_data["buttons"][12], "click")
        self.tg.button(self.drive_data["buttons"][2], "click")
        Sel().refresh()
        assert_true(map_name in self.tg.getMapList())
        #Rename QoS Map
        new_map_name = genRandomChar("alphabet", 8)
        self.step.genStep("Rename the QoS Map as '%s'." % new_map_name)
        self.tg.button(self.drive_data["buttons"][11], "click")
        self.tg.be.inputbox(ui_name = self.el['inputbox rename_map_name'],ignore_hidden=True).set(new_map_name)
        self.tg.button(self.drive_data["buttons"][14], "click")
        time.sleep(2)
        self.tg.button(self.drive_data["buttons"][2], "click")
        Sel().refresh()
        assert_true(new_map_name in self.tg.getMapList())
        assert_false(map_name in self.tg.getMapList())
        #Delete QoS Map
        self.step.genStep("Delete the QoS Map(%s)." % new_map_name)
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
