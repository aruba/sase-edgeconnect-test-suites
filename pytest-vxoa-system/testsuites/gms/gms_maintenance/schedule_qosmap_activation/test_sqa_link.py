import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.schedule_qosmap_activation,
    pytest.mark.TestSqaLink
]
class TestSqaLink(unittest.TestCase):
    """
    sel-677:Verify link "View Currently Scheduled Jobs" works correctly.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ScheduleQA()
        self.nav_page = ScheduledJobsTab()
        self.tree = DynaTree()
        self.tree.select(self.tree.el['link tree_root'])
        self.menu = Menu()
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
    
    def test_SqaLink(self):
        tabnav = TabNav()
        
        self.step.genStep("Click '%s' link." % self.page.el['text def_link'])
        self.page.be.text(ui_name=self.page.el['text def_link']).click(5)
        
        self.step.genInfo("Verify only one '%s' tab is opened." % self.nav_page.menu_nav[1])
        opened_tabs = tabnav.openedTabs()
        self.step.genInfo("Navigation: %s" % opened_tabs)
        assert_true(self.nav_page.menu_nav[1] in opened_tabs)
        assert_equal(opened_tabs.count(self.nav_page.menu_nav[1]),1)
        
        self.step.genInfo("Verify '%s' tab is navigated." % self.nav_page.menu_nav[1])
        assert_equal(tabnav.activeTab(), self.nav_page.menu_nav[1])
        
        self.step.genStep("Re-open the dialog '%s'." % self.page.menu_nav[1])
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep("Click '%s' link." % self.page.el['text def_link'])
        self.page.be.text(ui_name=self.page.el['text def_link']).click(5)
        
        self.step.genStep("Verify only one '%s' tab is displayed." % self.nav_page.menu_nav[1])
        opened_tabs = tabnav.openedTabs()
        self.step.genInfo("Navigation: %s" % opened_tabs)
        assert_true(self.nav_page.menu_nav[1] in opened_tabs)
        assert_equal(opened_tabs.count(self.nav_page.menu_nav[1]),1)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
