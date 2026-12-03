import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.OverlayManagerSettings,
    pytest.mark.test_overlay_manager_settings_validation
]
class TestOverlayManagerSettingsValidation(unittest.TestCase):
    """
    Validation Overlay Manager Settings about Polling Interval and Auto Flow Re-Classify inputboxes.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()      
        self.report = OverlayManagerSettings()

    def test_OverlayManagerSettings_validation(self):
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])

        self.step.genStep("first to validate for 'inputbox polling','Auto Flow Re-Classify'")
        invalid_port =[genRandomChar('alphabet', 8),'-2']
        valid_num = str(random.randint(60, 65534))
        large_auto = str(random.randint(65536,80000))
        valid_auto_data = str(random.randint(0,65535))
        
        auto_put = self.report.be.inputbox(ui_name=self.report.el['inputbox auto_flow'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath)
        polling_put = self.report.be.inputbox(ui_name=self.report.el['inputbox polling'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath)
        for port in invalid_port:
            polling_put.set(port)
            assert_true(self.report.be.text(ui_name=self.report.el['text unvalid'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).is_displayed())
            auto_put.set(port)
            assert_true(self.report.be.text(ui_name=self.report.el['text less_zero'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).is_displayed())

        self.step.genStep("enter right data for polling Interval")
        polling_put.set(valid_num)
        
        auto_put.set(large_auto)
        assert_true(self.report.be.text(ui_name=self.report.el['text large_invalid'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).is_displayed())
        
        self.step.genStep("set right data in 'Auto Flow Re-Classify' and then save")
        auto_put.set(valid_auto_data)
        self.report.be.button(ui_name=self.report.el['button save'],section=self.report.be.icon(attr=self.report.el['icon whole_page']).xpath).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text success']).is_displayed())

        self.step.genStep("compare with restapi about polling and auto flow")
        com_polling_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)['pollingInterval']
        get_auto_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)['autoReclassifyValues']
        assert_equal(str(com_polling_data),valid_num)
        assert_equal(str(get_auto_data),valid_auto_data)
        
    def tearDown(self):
        try:
            postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, {"enable": False,"tunnelMode": "ipsec","resetAllFlows": False})
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        

        


