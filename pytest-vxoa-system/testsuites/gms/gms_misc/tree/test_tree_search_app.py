import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.tree,
    pytest.mark.test_tree_search_app
]

class TesttreeSearchApp(unittest.TestCase):
    """
    Verify "search appliance" function work normally
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        
    def test_tree_Search_App(self):
        appname = self.tree.getAppliances()
        self.step.genInfo("get the appliance name %s" % appname)
        set_data = genRandomChar('alphabet', 8)
        
        self.step.genStep("set the appliance name")
        self.tree.be.inputbox(section=self.tree.be.icon(attr=self.tree.el['icon tree'],ignore_hidden=True).xpath).set(appname[0])
        assert_true(appname[0] in self.tree.be.icon(attr=self.tree.el['icon silver_tree'],ignore_hidden=True).text)
        assert_false(appname[1] in self.tree.be.icon(attr=self.tree.el['icon silver_tree'],ignore_hidden=True).text)

        self.step.genStep("click clear button and check the results")
        assert_true(self.tree.be.icon(attr=self.tree.el['icon close'],section=self.tree.be.icon(attr=self.tree.el['icon tree'],ignore_hidden=True).xpath).is_displayed())
        self.tree.be.icon(attr=self.tree.el['icon close'],section=self.tree.be.icon(attr=self.tree.el['icon tree'],ignore_hidden=True).xpath).click(1)
        assert_true(appname[0] in self.tree.be.icon(attr=self.tree.el['icon silver_tree'],ignore_hidden=True).text)
        assert_true(appname[1] in self.tree.be.icon(attr=self.tree.el['icon silver_tree'],ignore_hidden=True).text)

        self.step.genStep("set the appliance b name")
        self.tree.be.inputbox(section=self.tree.be.icon(attr=self.tree.el['icon tree'],ignore_hidden=True).xpath).set(appname[1])
        assert_true(appname[1] in self.tree.be.icon(attr=self.tree.el['icon silver_tree'],ignore_hidden=True).text)
        assert_false(appname[0] in self.tree.be.icon(attr=self.tree.el['icon silver_tree'],ignore_hidden=True).text)

        self.step.genStep("set the random name and check")
        self.tree.be.inputbox(section=self.tree.be.icon(attr=self.tree.el['icon tree'],ignore_hidden=True).xpath).set(set_data)
        assert_equal("",self.tree.be.icon(attr=self.tree.el['icon silver_tree'],ignore_hidden=True).text)
        self.tree.be.icon(attr=self.tree.el['icon close'],section=self.tree.be.icon(attr=self.tree.el['icon tree'],ignore_hidden=True).xpath).click(1)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
