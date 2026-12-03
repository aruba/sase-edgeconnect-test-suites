import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.tree,
    pytest.mark.test_context_menu_option
]

class TestContextMenuOption(unittest.TestCase):
    """
    Verify display different menu when we select different tree context menu
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.apps = self.tree.getAppliances()
        self.expect_result_root = self.drive_data["context_menu_root"]
        self.expect_result_group = self.drive_data["context_menu_group"]
        self.expect_result_app = self.drive_data["context_menu_app"]
        self.expect_result_group2 = []
    
    def test_contextMenuOption(self):
        context_menu_root = self.tree.getContextMenu(self.drive_data["tree_root"][0])
        self.tree.closeContextMenu()
        self.step.genStep("Verify root tree node: context menu %s, expected result %s" % (context_menu_root, self.expect_result_root))
        assert_equal(context_menu_root, self.expect_result_root)
        appname = self.tree.getAppIPName()
        appliancename = appname[0][0] + " (" + appname[0][1] + ")"
        group_name = self.tree.getParent(appliancename)
        context_menu_group = self.tree.getContextMenu(group_name)
        self.tree.closeContextMenu()
        self.step.genStep("Verify group tree node: context menu %s, expected result %s" % (context_menu_group, self.expect_result_group))
        assert_equal(context_menu_group, self.expect_result_group)
        context_menu_app = self.tree.getContextMenu(self.apps[0])
        self.tree.closeContextMenu()
        self.step.genStep("Verify appliance tree node: context menu %s, expected result %s" % (context_menu_app, self.expect_result_app))
        assert_equal(context_menu_app, self.expect_result_app)
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
