import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.tree,
    pytest.mark.test_change_group
]
class TestChangeGroup(unittest.TestCase):
    """
    Verify the function of "Change group" in appliance menu work properly.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        #Add group
        self.tree = DynaTree()
        self.new_group = genRandomChar("alphabet", 8)
        tree_root = self.drive_data["tree_root"][0]
        self.tree.addGroup(self.new_group, tree_root)
        
    def test_changeGroup(self):
        self.step.genStep("Select a appliance and get the current group name.")
        appname = self.tree.getAppIPName()
        appliancename = appname[0][0] + " (" + appname[0][1] + ")"
        old_group = self.tree.getParent(appliancename)
        self.step.genInfo("Appliance(%s) is selected, and the current group is '%s'" % (appliancename,old_group))
        #Change appliance group from old group to new group.
        self.step.genStep("Change the appliance(%s) group from '%s' to '%s'." % (appliancename, old_group, self.new_group))
        self.tree.changeGroup(appliancename, self.new_group)
        self.step.genStep("Verify that current group of appliance '%s' is '%s'." % (appliancename, self.new_group))
        assert_true(assertRecordsEqual(self.tree.getParent(appliancename), self.new_group))
        #Change back.
        self.step.genStep("Change the appliance(%s) group from '%s' to '%s'." % (appliancename, self.new_group, old_group))
        self.tree.changeGroup(appliancename, old_group)
        self.step.genStep("Verify that current group of appliance '%s' is '%s'." % (appliancename, old_group))
        assert_true(assertRecordsEqual(self.tree.getParent(appliancename), old_group))
        
    def tearDown(self):
        try:
            self.tree.deleteGroup(self.new_group)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
