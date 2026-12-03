import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.removefromorchandaccount,
    pytest.mark.test_remove_from_orch_and_account_disselect_app
]
class TestRemoveFromOrchAndAccountDisselectApp(unittest.TestCase):
    """
    Verify remove from orchstrator and account page disselect app
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu() 
        
    def test_RemoveFromOrchAndAccountDisselectApp(self):
        self.step.genStep("disselect any appliance and open the page")
        self.report = RemoveFromOrchAndAccount()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        assert_true(self.report.be.icon(attr=self.report.el['icon del_info'],ignore_hidden=True).is_displayed())
        self.report.be.button(ui_name=self.report.el['button def_close'],section=self.report.el['section delete_error']).click(1)
        
        self.step.genStep("select whole appliance and open the page")
        self.tree = DynaTree()
        self.tree.select(self.tree.el['link tree_root'])
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        assert_true(self.report.be.icon(attr=self.report.el['icon del_info'],ignore_hidden=True).is_displayed())
        self.report.be.button(ui_name=self.report.el['button def_close'],section=self.report.el['section delete_error']).click(1)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

        
