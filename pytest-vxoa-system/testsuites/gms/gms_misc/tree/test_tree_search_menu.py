import pytest
from api.common.gms_dependency import *
from selenium.webdriver.common.keys import Keys

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.tree,
    pytest.mark.test_tree_search_menu
]

class TesttreeSearchMenu(unittest.TestCase):
    """
    Verify "search menu" function work normally
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.menu = Menu()
        self.page = RoutePolicyTab()
        self.top = Topology()
        self.tabnav = TabNav()

    def getAvailableDropDownValues(self, drop_down_list):
        ddl = drop_down_list.loc
        values = []
        ddl.clear()
        i = 0
        while True:
            time.sleep(0.5)
            ddl.send_keys(Keys.ARROW_DOWN)
            values.append(drop_down_list.value)
            if len(values) != 1 and values[0] == values[-1]:
                break
            i += 1
            if i == 12:
                break
        ddl.send_keys(Keys.ESCAPE)
        return values[:-1]
        
    def test_tree_Search_Menu(self):  
        self.step.genStep("click search menu and set topology")
        input_menu = self.tree.be.inputbox(section=self.tree.be.icon(attr=self.tree.el['icon search_menu']).xpath)
        input_menu.click(3)
        self.step.genStep("verify set the wrong 'routess' , the data will become empty")
        input_menu.set("route")
        time.sleep(5)
        input_menu.loc.send_keys('ss')
        time.sleep(5)
        assert_equal("",input_menu.value)
        
        input_menu.set("topology")
        time.sleep(5)
        input_menu.loc.send_keys('\ue007')
        time.sleep(2)
        self.step.genInfo("Verify only one '%s' tab is opened." % self.top.menu_nav[1])
        opened_tabs = self.tabnav.openedTabs()
        self.step.genInfo("topology: %s" % opened_tabs)
        assert_true(self.top.menu_nav[1] in opened_tabs)
        assert_equal(opened_tabs.count(self.top.menu_nav[1]),1)

        self.step.genStep("click search menu and set route")
        input_menu.set("route")
        time.sleep(5)
        input_menu.loc.send_keys('\ue007')
        time.sleep(2)
        self.step.genInfo("Verify only one '%s' tab is opened." % self.page.menu_nav[1])
        opened_tabs = self.tabnav.openedTabs()
        self.step.genInfo("licenses: %s" % opened_tabs)
        assert_true(self.page.menu_nav[1] in opened_tabs)
        assert_equal(opened_tabs.count(self.page.menu_nav[1]),1)
        
        self.step.genStep("verify the search list results under search menu")
        self.rest_all_values = ['Configuration -> Networking -> Routes', 'route', 'Configuration -> Policies -> Route Policies']
        input_menu.set("route")
        time.sleep(5)
        web_all_values = self.getAvailableDropDownValues(input_menu)
        assert_equal(self.rest_all_values,web_all_values)


    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
