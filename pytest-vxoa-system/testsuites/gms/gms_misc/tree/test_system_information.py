import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.tree,
    pytest.mark.test_system_information
]
class TestTreeSystemInformation(unittest.TestCase):
    """
    Verify the function of "System information" in tree context menu work properly
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        assert_true(Login().login())
        self.menu_selected = self.drive_data["context_menu_app"][1]

    def test_treeSystemInformation(self):
        tree = DynaTree()
        appnames = tree.getAppIPName()
        for app in appnames:
            appliancename = app[0] + " (" + app[1] + ")"
            self.step.genStep("Select appliance '%s' and select context menu '%s'" % (app[0], self.menu_selected))
            tree.selectContextMenu(appliancename, self.menu_selected)
            time.sleep(3)
            self.step.genStep("Get system information from web ui")
            sys_info = tree.getSysInfo()
            self.step.genStep("Get system information from database")
            sql_query = self.drive_data["sys_info_db"][0] % app[0]
            db_result = doJsonSQL(sql_query)
            num = 0
            self.step.genStep("Verify system information")
            for name in self.drive_data["sys_info_ui"]:
                self.step.genInfo("Verify %s (Web UI: %s. Database: %s)" %(name, sys_info[name], db_result[0][num]))
                assert_equal(sys_info[name], str(db_result[0][num]))
                num += 1

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
