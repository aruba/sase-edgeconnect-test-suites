import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.tree,
    pytest.mark.test_group_rename
]

class TestGroupRename(unittest.TestCase):
    """
    Verify the function of "Rename" in group menu work properly
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.new_name = genRandomChar("alphabet", 8)
        appname = self.tree.getAppIPName()
        appliancename = appname[0][0] + " (" + appname[0][1] + ")"
        self.old_name = self.tree.getParent(appliancename)
        
    def test_groupRename(self):
        self.step.genStep("Rename group from %s to %s" % (self.old_name, self.new_name))
        assert_true(self.tree.renameGroup(self.old_name, self.new_name))
        assert_true(self.tree.isNodePresent(self.new_name))
        assert_true(self.tree.renameGroup(self.new_name, self.old_name))
        assert_true(self.tree.isNodePresent(self.old_name))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
