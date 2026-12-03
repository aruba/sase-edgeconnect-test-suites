import pytest
from api.common.gms_dependency import *
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.tech_support,
    pytest.mark.test_tech_support_search
]
class TestTechSupportSearch(unittest.TestCase):
    """
    Verify the search field can work correctly in Tech Support tab
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_TechSupportSearch(self):
        ts = TechSupport()
        el = ts.be.el['gms_tech_support']
        menu = Menu()
        menu.open(ts.menu_nav[0],ts.menu_nav[1])
        self.step.genStep("Select one appliance in the tree")
        tree = DynaTree()
        tree.select(tree.getAppliances()[0])
        self.step.genStep("Switch to Log view")
        ts.be.text(ui_name=el['text view_log'], section=el['section view_file']).click(1)
        
        self.step.genStep("Select a file name, and input it into search field")
        orig_table = ts.tb.data()
        flt_table = [x for x in orig_table if '.' in x[2]]
        row = random.randint(0, len(flt_table)-1)
        filename = flt_table[row][2]
        ts.be.inputbox(ui_name=el['inputbox search']).set(filename)
        search_table = ts.tb.data()
        self.step.genInfo("Expected: %s. Actual: %s." % ([flt_table[row]], search_table))
        assert_equal([flt_table[row]], search_table)
        
        self.step.genStep("Clear search field and verify the table")
        ts.be.inputbox(ui_name=el['inputbox search']).set('\ue003')
        clear_table = ts.tb.data()
        self.step.genInfo("Expected: %s. Actual: %s." % (orig_table, clear_table))
        assert_true(assertRecordsEqual(orig_table, clear_table))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
