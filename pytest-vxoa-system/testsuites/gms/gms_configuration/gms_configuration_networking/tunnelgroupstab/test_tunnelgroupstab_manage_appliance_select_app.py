import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_manage_appliance_select_app
]
class TestTunnelGroupstabManageApplianceSelectapp(unittest.TestCase):
    """
    Verify Apply overlays page when select different app, it return the right data
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = TunnelgroupsTab(False)
        self.page = TunnelgroupsTab()
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])

    def test_TunnelGroupstab_ManageAppliance_Select_app(self):
        self.el_section = self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden = True).xpath
        self.page.be.link(ui_name=self.page.el['link def_manage_app'],section=self.el_section).click(1)
        
        self.tree = DynaTree()            
        selected_apps = []
        apps = self.tree.getAppIPName()
        for app_ip,app_name in apps:
            app = "%s (%s)" % (app_ip,app_name)
            self.step.genStep("Select a appliance(%s) in the tree." % app)
            self.tree.select(app)
            time.sleep(10)
            selected_apps.append([app_name,app_ip])
            tb_content = self.report.tb.data(columns=[self.report.el['table def_app_host'],self.report.el['table def_app_ip']])
            self.step.genInfo('Table Content: %s. Expected value: %s' % (tb_content,selected_apps))
            assert_true(assertRecordsEqual(tb_content,selected_apps))
        
        for app_ip,app_name in apps:
            app = "%s (%s)" % (app_ip,app_name)
            self.step.genStep("Deselect a appliance(%s) in the tree." % app)
            self.tree.disselect(app)
            selected_apps.remove([app_name,app_ip])
            time.sleep(10)
            tb_content = self.report.tb.data(columns=[self.report.el['table def_app_host'],self.report.el['table def_app_ip']])
            if selected_apps:
                self.step.genInfo('Table Content: %s. Expected value: %s' % (tb_content,selected_apps))
                assert_true(assertRecordsEqual(tb_content,selected_apps))
            else:
                exp_apps = [[x[1],x[0]] for x in apps]
                self.step.genInfo('Table Content: %s. Expected value: %s' % (tb_content,exp_apps))
                assert_true(assertRecordsEqual(tb_content,exp_apps))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
