import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.tree,
    pytest.mark.test_appliance_manager
]
class TestTreeApplianceManager(unittest.TestCase):
    """
    Verify the function of "Appliance Manager" in context menu work properly.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu_selected = self.drive_data["context_menu_app"][0]

    def test_treeApplianceManager(self):
        gms_window = Sel().getCurrentWindow()
        tree = DynaTree()
        appnames = tree.getAppIPName()
        for app in appnames:
            appliancename = app[0] + " (" + app[1] + ")"
            self.step.genStep("Select appliance '%s' and select context menu '%s'" % (app[0], self.menu_selected))
            tree.selectContextMenu(appliancename, self.menu_selected)
            self.step.genStep("Switch to the pop-up appliance window")
            app_window = Sel().getAllWindows()[-1]
            Sel().switchWindow(app_window)
            self.step.genStep("Get the appliance window title")
            time.sleep(30)
            title = Sel().title()
            self.step.genStep("Verify the appliance window title")
            self.step.genInfo("Appliance %s window title: %s" % (app[1], title))
            assert_true(app[1] in title)
            self.step.genStep("Close appliance window and switch to gms window")
            Sel().closeCurrentWindow()
            Sel().switchWindow(gms_window)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
