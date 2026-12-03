import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.schedule_qosmap_activation,
    pytest.mark.TestSqaSelectTreeNodes
]
class TestSqaSelectTreeNode(unittest.TestCase):
    """
    sel-678 : Verify correct name is displayed when selecting different appliances or groups.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ScheduleQA()
        self.tree = DynaTree()
        self.menu = Menu()
    
    def test_SqaSelectTreeNode(self):
        self.step.genStep('Select an appliance from the tree and open the dialog.')
        node = random.choice(self.tree.getAppliances())
        self.tree.select(node)
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Verify "%s" is in tb1.' % node)
        assert_equal([[node]], self.page.tb1.data())
        
        self.step.genStep('Close the dialog.')
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(2)
        
        self.step.genStep('Select a group from the tree and open the dialog.')
        node = self.tree.getParent(node)
        self.tree.select(node)
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Verify "%s" is in tb1.' % node)
        assert_equal([[node]], self.page.tb1.data())
        
        self.step.genStep('Close the dialog.')
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(2)
        
        self.step.genStep('Select tree root from the tree and open the dialog.')
        exp_nodes = []
        for node in list(self.tree.tree.keys()):
            if self.tree.tree[node]['parent'] == self.tree.el['link tree_root']:
                exp_nodes.append([node])
        self.tree.select(self.tree.el['link tree_root'])
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Verify "%s" is in tb1.' % exp_nodes)
        assert_true(assertRecordsEqual(exp_nodes, self.page.tb1.data()))
        
        self.step.genStep('Close the dialog.')
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(2)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
