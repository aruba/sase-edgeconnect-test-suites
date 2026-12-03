import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.vrrptab,
    pytest.mark.test_vrrptab_refresh
]
class TestVRRPTabRefresh(ReportRefreshTemp,unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" button in VRRP tab.
    author: rwei
    """
    def init(self):
        self.report = VRRPTab()
    
    def before(self):
        self.exp_msg = self.report.el['text fail_to_get_data'] % self.app2['name'].upper()
        self.sps = [self.app1, self.app2]
        spsessions = [ApplianceSession(x) for x in self.sps]
        list(map(lambda x: assert_true(setSystemMode(x, 'router')), spsessions))
        list(map(lambda x: x.close(), spsessions))
        spsessions2 = [ApplianceSession(x) for x in self.sps]
        list(map(lambda x: x.execute("interface wan0 vrrp %s ip %s" % (random.randint(1,255), genIpAddr()[0])), spsessions2))
        list(map(lambda x: x.close(), spsessions2))
        
    def getUIReport(self):
        self.ui_rep = self.report.tb.data(columns=[self.report.el['table edit'],self.report.el['table state_uptime']], included=False)
    
    def test_VRRPTabRefresh(self):
        self.reportRefreshTemp(False)
    
    def tearDown(self):
        try:
            if self.spsession:
                session.waitForAppliancesToReboot([self.spsession])
                self.spsession.close()
                time.sleep(30)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            spsessions = [ApplianceSession(x) for x in self.sps]
            list(map(lambda x: assert_true(setSystemMode(x, 'bridge')), spsessions))
            list(map(lambda x: x.close(), spsessions))
