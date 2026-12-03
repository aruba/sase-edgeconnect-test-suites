import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.vrrptab,
    pytest.mark.test_vrrptab_export
]
class TestVRRPTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button in VRRP tab.
    author: rwei
    """
    def init(self):
        self.report = VRRPTab()
        self.file_name = 'vrrpReport-%m-%d-%Y.csv'
        self.file_title = 'Vrrp Report'
        self.columns = ([self.report.el['table edit'],self.report.el['table state_uptime']], False)
    
    def before(self):
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        spsessions = [ApplianceSession(x) for x in self.sps]
        list(map(lambda x: assert_true(setSystemMode(x, 'router')), spsessions))
        list(map(lambda x: x.close(), spsessions))
        spsessions2 = [ApplianceSession(x) for x in self.sps]
        list(map(lambda x: x.execute("interface wan0 vrrp %s ip %s" % (random.randint(1,255), genIpAddr()[0])), spsessions2))
        list(map(lambda x: x.close(), spsessions2))
    
    def test_VRRPTabExport(self):
        self.reportExportTemp(False)
    
    def tearDown(self):
        try:
            self.sel_session.execute(self.rm_downloads)
            self.sel_session.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            spsessions = [ApplianceSession(x) for x in self.sps]
            list(map(lambda x: assert_true(setSystemMode(x, 'bridge')), spsessions))
            list(map(lambda x: x.close(), spsessions))
