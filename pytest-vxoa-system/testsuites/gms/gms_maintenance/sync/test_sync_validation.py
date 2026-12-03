import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.sync,
    pytest.mark.test_SyncValidation
]
class TestSyncValidation(unittest.TestCase):
    """
    Validation test for Synchronize.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_SyncValidation(self):
        sync = Sync()
        menu = Menu()
        tree = DynaTree()
        
        self.step.genStep("Dis-select all appliances.")
        tree.disselect(tree.el['link tree_root'])
        
        self.step.genStep("Open sync dialog")
        menu.open(sync.menu_nav[0], sync.menu_nav[1])
            
        self.step.genStep("Verify sync dialog is displayed.")
        dlg = sync.be.icon(attr=sync.be.el['common_element']['icon main_dlg'])
        assert_true(dlg.is_displayed())
        
        self.step.genStep("Close the Sync dialog and verify sync dialog is concealed.")
        sync.be.button(ui_name=sync.el['button close']).click()
        assert_false(dlg.is_displayed())
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
