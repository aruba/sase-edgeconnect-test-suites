import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.debugfiles,
    pytest.mark.test_support_debug_disk_usage
]
class TestDebugFilesDiskUsage(unittest.TestCase):
    """
    sel-638: Verify the disk usage is correct - Debug Files page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        applianceCliToShell(self.spsession)
        
    def test_DebugFilesDiskUsage(self):
        self.page = SupportDebug()
        self.step.genStep("Get disk usage from Shell")
        response = self.spsession.execute('df').split('\r')
        info = [x for x in response if '/var' in x][0].split()
        percent_shell = info[4]
        available_shell = int(info[3])/1024
        self.step.genStep("Get disk usage from WebUI")
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click()
        self.page.waitWaitingDialogInvisiable()
        percent_webui = self.page.be.icon(attr=self.page.el['icon disk_percent']).text
        disk_webui = self.page.be.icon(attr=self.page.el['icon disk_available'], num=2).text
        available_webui = int(disk_webui[0:-3].replace(',', ''))
        self.step.genInfo("WebUI: %s, %s MB. Shell: %s, %s MB" % (percent_webui,available_webui,percent_shell,available_shell))
        assert_equal(percent_webui, percent_shell)
        assert_true(abs(available_webui - available_shell) <= 10)
        
    def tearDown(self):
        try:
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
