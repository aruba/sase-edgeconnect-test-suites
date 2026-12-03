import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.OverlayManagerSettings,
    pytest.mark.test_overlay_manager_settings_function
]
class TestOverlayManagerSettingsFunction(unittest.TestCase):
    """
    Verify Overlay Manager Settings function work fine
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()      
        self.report = OverlayManagerSettings()
        
    def test_OverlayManagerSettings_Function(self):
        self.step.genStep("first disable the checkbox")
        self.post_data = {
                    "enable": "false",
                    "autoReclassifyValues": 0,
                    "resetAllFlows": "false",
                    "tunnelMode": "",
                    "ipsecPresharedKey": "",
                    "pollingInterval": 70,
                    "settings": {
                        }
                    }

        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, self.post_data)
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])

        self.step.genStep(" check the status,then enable the checkbox and cancel")
        assert_equal(self.report.el['text pause'],self.report.be.icon(attr=self.report.el['icon is_running'],ignore_hidden = True).text)
        self.report.be.checkbox(ui_name=self.report.el['checkbox enable'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).set(True)
        self.report.be.button(ui_name=self.report.el['button close']).click(1)
        
        self.step.genInfo("reopen the page and check the status is still paused")
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        assert_equal(self.report.el['text pause'],self.report.be.icon(attr=self.report.el['icon is_running'],ignore_hidden = True).text)
        
        self.step.genStep("enable the checkbox and save , check the status")
        self.report.be.checkbox(ui_name=self.report.el['checkbox enable'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).set(True)
        self.report.be.checkbox(ui_name=self.report.el['checkbox reset_flow'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).set(True)
        self.report.be.button(ui_name=self.report.el['button save']).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text success']).is_displayed())
        
        self.step.genStep("reopen the page and check the restapi , status")
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        rest_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)['enable']
        self.step.genInfo("rest data: %s" % rest_data)
        assert_equal(rest_data,True)
        assert_equal(self.report.el['text running'],self.report.be.icon(attr=self.report.el['icon is_running'],ignore_hidden = True).text)
        
        flow_data =getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)['resetAllFlows']
        assert_equal(flow_data,True)

        self.step.genStep("disable and then save, check the results")
        self.report.be.checkbox(ui_name=self.report.el['checkbox enable'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).set(False)
        self.report.be.checkbox(ui_name=self.report.el['checkbox reset_flow'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).set(False)
        self.report.be.button(ui_name=self.report.el['button save']).click(1)
        last_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)['enable']
        assert_equal(last_data,False)
        
        flow_last_data=getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)['resetAllFlows']
        assert_equal(flow_last_data,False)
        
    def tearDown(self):
        try:
            postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, self.post_data)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
