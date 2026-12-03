import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.tree,
    pytest.mark.test_add_del_group
]
class TestAddDelGroup(unittest.TestCase):
    """
    Verify the functions of "Add group" and "Delete" in group menu work properly
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_addDelGroup(self):
        groupname = genRandomChar("alphabet", 8)
        subgroupname = genRandomChar("alphabet", 8)
        tree_root = self.drive_data["tree_root"][0]
        tree = DynaTree()
        #Add group
        self.step.genStep("Add a new group(%s) in the '%s' node." % (groupname,tree_root))
        tree.addGroup(groupname, tree_root)
        self.step.genStep("Verify that the new group(%s) is added, and the parent node is %s." % (groupname,tree_root))
        assert_true(tree.isNodePresent(groupname))
        assert_true(assertRecordsEqual(tree.getParent(groupname), tree_root))
        self.step.genStep("Add a new sub-group(%s) in the '%s' node." % (subgroupname,groupname))
        tree.addGroup(subgroupname,groupname)
        self.step.genStep("Verify that the sub-group(%s) is added, and the parent node is %s." % (subgroupname,groupname))
        assert_true(tree.isNodePresent(subgroupname))
        assert_true(assertRecordsEqual(tree.getParent(subgroupname), groupname))
        #Delete group
        self.step.genStep("Delete the group(%s)." % subgroupname)
        tree.deleteGroup(subgroupname)
        self.step.genStep("Verify that the group(%s) is deleted." % subgroupname)
        assert_false(tree.isNodePresent(subgroupname))
        self.step.genStep("Verify that the group(%s) is deleted." % groupname)
        tree.deleteGroup(groupname)
        assert_false(tree.isNodePresent(groupname))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
