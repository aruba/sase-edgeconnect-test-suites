import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.dhcp_server,
    pytest.mark.test_dhcp_server_con_save_no_dhcp
]
class TestDhcpServerConSaveNoDhcp(unittest.TestCase):
    """
    Verify 'Save' can work well --  Dhcp Server Configuration No Dhcp Report
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.gms_menu = Menu()
        self.report = ConfDhcpServer(True)
        
    def test_dhcpServerConSaveNoDhcp(self):
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.step.genStep("Select No Dhcp")
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton no_dhcp'],ignore_hidden=True, section=self.report.be.icon(attr=self.report.el['icon dhcp_server_container']).xpath).click(1)
        
        self.step.genStep("Click the 'save' button")
        self.report.be.button(ui_name=self.report.el['button def_save']).click()
        assert_true(self.report.be.text(ui_name=self.report.el['text save_suc_message']).is_displayed())
        
        self.step.genStep("Verify the Rest data has been updated")
        rest_data = getGmsRestSession(GmsRestURL.DHCPCONFIG)
        self.step.genInfo("rest_data === %s" %rest_data)
        
        mode_rest = rest_data["mode"]
        assert_equal(mode_rest, "none")
        
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
