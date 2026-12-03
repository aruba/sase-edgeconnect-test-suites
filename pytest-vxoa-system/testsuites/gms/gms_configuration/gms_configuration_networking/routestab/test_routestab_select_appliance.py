import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.routestab,
    pytest.mark.test_routestab_select_appliance
]
class TestRoutesTabSelectAppliance(unittest.TestCase):
    """
    sel-1309:Verify correct info is displayed when selecting/deselecting appliances.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.report = RoutesTab()
        self.tree = DynaTree()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_RoutesTabSelectAppliance(self):
        apps = self.tree.getAppliances()
        self.selected = []
        for app in apps:
            self.step.genStep("Select appliance %s from tree." % app)
            self.tree.select(app)
            self.report.waitWaitingDialogInvisiable()
            self.selected.append(app)
            self.__verify()
        
        for app in apps:
            self.step.genStep("Deselect appliance '%s' from tree." % app)
            self.tree.disselect(app)
            self.report.waitWaitingDialogInvisiable()
            self.selected.remove(app)
            self.__verify()
    
    def __verify(self):
        self.step.genInfo("These appliances are currently selected: %s." % self.selected)
        if len(self.selected) == 1:
            self.step.genStep("Verify text '%s' goes away and mgmt, wan, lan tables are showed." % self.report.el['text select_app'])
            for label in [self.report.el['text mgmt'], self.report.el['text wan'], self.report.el['text lan']]:
                assert_true(self.report.be.text(ui_name=label, section=self.report.be.icon(attr=self.report.el['icon main_sec']).loc).is_displayed())
        else:
            self.step.genStep("Verify text '%s' is displayed." % self.report.el['text select_app'])
            assert_true(self.report.be.text(ui_name=self.report.el['text select_app']).is_displayed())
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            
