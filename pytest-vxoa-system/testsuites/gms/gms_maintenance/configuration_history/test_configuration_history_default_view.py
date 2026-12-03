import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.configurationhistory,
    pytest.mark.test_configuration_history_default_view,
    pytest.mark.sanity_test
]
class TestConfigurationHistoryDefaultView(unittest.TestCase):
    """
    Verify the default view of Configuration History tab
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tree = DynaTree()
        self.page = ConfigurationHistoryTab()

    def test_configurationHistoryDefaultView(self):
        self.step.genStep("Select one appliance")
        sp1 = ApMgmGlobals.getAppliance()
        sp1_name = sp1['name'].upper()
        sp1_ip = sp1['mgmt_addr']
        self.tree.select("%s (%s)" % (sp1_ip, sp1_name))
        
        self.step.genStep('Open the Configuration History dialog directly.')
        gms_menu = Menu()
        gms_menu.open(self.page.menu_nav[0], self.page.menu_nav[1])
        
        self.step.genStep('Verify the title is displayed .')
        icon_title = self.page.be.icon(attr=self.page.el['icon dialog'],attr_partial=False).xpath
        self.page.be.text(ui_name=self.page.el['text title'],section=icon_title).is_displayed()
        
        self.step.genStep('Verify the button is displayed .')
        self.page.be.button(ui_name=self.page.el['button compare']).is_displayed()
        self.page.be.button(ui_name=self.page.el['button close']).is_displayed()
        
        self.step.genStep('Verify the inputbox and text are displayed .')
        self.page.be.text(ui_name=self.page.el['text sel_rec']).is_displayed()
        self.page.be.inputbox(ui_name=self.page.el['inputbox search']).is_displayed()
        self.page.be.text(ui_name=self.page.el['text com_res']).is_displayed()
        
        self.step.genStep('Verify the dailog will be closed after clicking the close button')
        title_dailog = self.page.be.text(ui_name=self.page.el['text title'],section=icon_title)
        assert_true(title_dailog.is_existed())
        self.page.be.button(ui_name=self.page.el['button close']).click()
        assert_false(title_dailog.is_existed())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
