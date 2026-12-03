import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.monitoring,
    pytest.mark.monvrrp,
    pytest.mark.test_mon_vrrp_refresh
]
class TestMonVRRPRefresh(unittest.TestCase):
    """
    sel-798: Verify the 'Refresh' button of 'Monitoring - VRRP'
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        
    def test_MonVRRPRefresh(self):
        mode = 'router'
        inf = 'wan0'
        self.step.genStep("Change deployment mode to %s mode" % mode)
        self.sp = ApMgmGlobals.getAppliance()
        spsession = ApplianceSession(self.sp)
        assert_true(setSystemMode(spsession, mode))
        spsession.close()
        assert_true(Login().login())
        
        self.page = MonVRRP()
        self.step.genStep("Verify data in the table is consistent with rest api")
        rest_data = self.page.parseRest(applianceGet(RestURL.VRRP))
        webui_data = self.page.tb.data(columns=[self.page.el['table state_uptime']], included=False)
        self.step.genInfo("WebUI: %s. Rest: %s." % (webui_data, rest_data))
        assert_true(assertRecordsEqual(webui_data, rest_data))
        self.page.be.button(ui_name=self.page.el['button refresh']).click(1)
        self.step.genStep("Add a vrrp from CLI")
        group_id = str(random.randint(1,255))
        vipaddr = genIpAddr()[0]
        cmd = "interface %s vrrp %s ip %s" % (inf, group_id, vipaddr)
        entry = [group_id, inf, vipaddr]
        self.step.genInfo("CMD: %s" % cmd)
        spsession2 = ApplianceSession(self.sp)
        spsession2.execute(cmd)
        spsession2.close()
        self.step.genStep("Wait 2 minutes and verify refresh message")
        time.sleep(120)
        assert_true(self.page.be.text(ui_name=self.page.el['text refresh_min_msg'] % 2).is_displayed())
        self.page.be.button(ui_name=self.page.el['button refresh']).click(1)
        self.page.waitWaitingDialogInvisiable()
        self.step.genStep("Verify data in the table is consistent with rest api")
        rest_data = self.page.parseRest(applianceGet(RestURL.VRRP))
        webui_data = self.page.tb.data(columns=[self.page.el['table state_uptime']], included=False)
        self.step.genInfo("WebUI: %s. Rest: %s." % (webui_data, rest_data))
        assert_true(assertRecordsEqual(webui_data, rest_data))
        self.step.genStep("Verify the added vrrp entry is in the table")
        webui_data = self.page.tb.data(columns=[self.page.el['table group_id'], self.page.el['table interface'], self.page.el['table virtual_ip']])
        assert_true(entry in webui_data)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            spsession = ApplianceSession(self.sp)
            setSystemMode(spsession, 'bridge')
            spsession.close()
