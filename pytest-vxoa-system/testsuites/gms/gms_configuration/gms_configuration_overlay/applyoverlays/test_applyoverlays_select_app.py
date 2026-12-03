import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.applyoverlays,
    pytest.mark.test_applyoverlays_select_app
]
class TestApplyOverlaysSelectapp(unittest.TestCase):
    """
    Verify Apply overlays page when select different app, it return the right data
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = ApplyOverlays()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])

    def test_Applyoverlays_Select_app(self):
        self.tree = DynaTree()            
        selected_apps = []
        apps = self.tree.getAppIPName()
        for app_ip,app_name in apps:
            app = "%s (%s)" % (app_ip,app_name)
            self.step.genStep("Select a appliance(%s) in the tree." % app)
            self.tree.select(app)
            selected_apps.append([app_name,app_ip])
            tb_content = self.report.tb.data(columns=[self.report.el['table app_host'],self.report.el['table app_ip']])
            self.step.genInfo('Table Content: %s. Expected value: %s' % (tb_content,selected_apps))
            assert_true(assertRecordsEqual(tb_content,selected_apps))
        
        for app_ip,app_name in apps:
            app = "%s (%s)" % (app_ip,app_name)
            self.step.genStep("Deselect a appliance(%s) in the tree." % app)
            self.tree.disselect(app)
            selected_apps.remove([app_name,app_ip])
            if selected_apps:
                tb_content = self.report.tb.data(columns=[self.report.el['table app_host'],self.report.el['table app_ip']])
                self.step.genInfo('Table Content: %s. Expected value: %s' % (tb_content,selected_apps))
                assert_true(assertRecordsEqual(tb_content,selected_apps))
            else:
                self.step.genInfo("Verify the message '%s' is displayed." % self.report.el['text sel_app'])
                assert_true(self.report.be.text(ui_name=self.report.el['text sel_app'],section=self.report.be.icon(attr=self.report.el['icon over_contain'])).is_displayed())
                
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
