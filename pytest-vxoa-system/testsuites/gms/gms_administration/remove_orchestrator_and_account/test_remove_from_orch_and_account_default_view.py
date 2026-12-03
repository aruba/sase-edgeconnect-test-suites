import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.removefromorchandaccount,
    pytest.mark.test_remove_from_orch_and_account_default_view
]
class TestRemoveFromOrchAndAccountDefaultView(unittest.TestCase):
    """
    Verify remove from orchestrator and account page's default view
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()      
        
    def test_RemoveFromOrchAndAccountDefaultView(self):
        self.tree = DynaTree()
        app = self.tree.getAppliances()[0]
        self.step.genStep("Selete a appliance(%s) in the tree." % app)
        self.tree.select(app)
        
        self.report = RemoveFromOrchAndAccount()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.step.genStep("verify the title,text and button,inputbox is displayed ")
        assert_true(self.report.be.text(ui_name=self.report.el['text title'],section=self.report.el['section title']).is_displayed())
        assert_true(self.report.el['text info'] in self.report.be.icon(attr=self.report.el['icon info_page'],ignore_hidden=True).text)
        assert_true(self.report.el['text con_code'] in self.report.be.icon(attr=self.report.el['icon info_page'],ignore_hidden=True).text)

        assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox code'],section=self.report.el['section title']).is_displayed())

        assert_false(self.report.be.button(ui_name=self.report.el['button def_delete'],section=self.report.el['section title']).is_enabled())
        assert_true(self.report.be.button(ui_name=self.report.el['button def_delete'],section=self.report.el['section title']).is_displayed())
        
        assert_true(self.report.be.button(ui_name=self.report.el['button def_cancel'],section=self.report.el['section title']).is_enabled())
        assert_true(self.report.be.button(ui_name=self.report.el['button def_cancel'],section=self.report.el['section title']).is_displayed())
        
    
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.report.el['button def_cancel']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
