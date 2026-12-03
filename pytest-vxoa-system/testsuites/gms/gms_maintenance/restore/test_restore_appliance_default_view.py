import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.restore,
    pytest.mark.TestRestoreApplianceDefaultView,
    pytest.mark.sanity_test
]
class TestRestoreApplianceDefaultView(unittest.TestCase):
    """
    Verify the default view of Appliance Restore and Reboot tab.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
         
    def test_RestoreApplianceDefaultView(self):
        tree = DynaTree()
        self.step.genStep('Select all appliances in the tree menu.')
        this_app = ApMgmGlobals.getAppliance()
        this_app_ip = this_app['mgmt_addr']
        this_app_name = this_app['name'].upper()
        this_app_node = this_app_ip + ' (' + this_app_name + ')'
        tree.select(this_app_node)
        
        self.step.genStep('Delete the testing data in table Configuration History.')
        self.page = ConfigurationHistoryTab()
        self.menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        self.current_tab = self.page.menu_nav[1]
        self.page.delCfg()
        self.page.be.button(ui_name=self.page.el['button close'], section=self.page.el['text title']).click(1)

        self.report= RestoreApp()
        self.report.openRestoreDlg()
        time.sleep(5)
        self.step.genStep("Verify table header is correct.")
        exp_hdr = list(self.report.be.dict_filter(self.report.elr, ['table ']).values())
        act_hdr = [x for x in self.report.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
        
        self.el_section = self.report.be.icon(attr=self.report.elr['icon whole'],ignore_hidden=True).xpath
        self.step.genStep("Verify all elements are displayed.")
        for key,val in list(self.report.be.dict_filter(self.report.elr,['button close','text def_']).items()):
            self.step.genInfo("Verify '%s' is displayed." % val)
            auto_set = self.report.be.auto_detect(element_type=key, ui_name=val, section=self.el_section)
            assert_true(auto_set.is_displayed() and auto_set.is_enabled())
        
        assert_true(self.report.be.button(ui_name=self.report.elr['button restore'],section=self.el_section).is_displayed())
        assert_false(self.report.be.button(ui_name=self.report.elr['button restore'],section=self.el_section).is_enabled())
        
        assert_true(self.report.be.icon(attr=self.report.elr['icon close'],section=self.el_section).is_displayed())
        assert_true(self.report.be.icon(attr=self.report.elr['icon close'],section=self.el_section).is_enabled())

    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.report.elb['button close'],section=self.el_section).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
