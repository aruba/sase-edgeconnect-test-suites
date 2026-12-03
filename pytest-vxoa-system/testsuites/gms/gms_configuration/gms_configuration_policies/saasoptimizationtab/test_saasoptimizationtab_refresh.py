import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_saasoptimizationtab_refresh
]

class TestsaasoptimizationTabRefresh(ReportRefreshTemp, unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" button.
    author: zzhou
    """
    def init(self):
        self.report = SaasoptimizationTab()
        
    def before(self):
        self.exp_msg = self.report.el['text fail_to_get_data'] % self.app2['name'].upper()

        self.spa = ApplianceSession(ApMgmGlobals.getAppliance())
        self.spa.execute("saas enable")
        self.spa.close()
        
        self.spb = ApplianceSession(ApMgmGlobals.getOtherAppliance())
        self.spb.execute("saas enable")
        self.spb.close()

    def getUIReport(self):
        time.sleep(2)
        self.ui_rep = self.report.tb.data(columns=[self.report.el['table edit']],included=False)
        for data in self.ui_rep:
            data[4] = data[4].split()[0]
            data[5] = ", ".join(sorted(data[5].split(', ')))
    
    def tearDown(self):
        try:
            if self.spsession:
                session.waitForAppliancesToReboot([self.spsession])
                self.spsession.close()
                time.sleep(30)
            self.spa = ApplianceSession(ApMgmGlobals.getAppliance())
            self.spa.execute("saas disable")
            self.spa.close()
            self.spb = ApplianceSession(ApMgmGlobals.getOtherAppliance())
            self.spb.execute("saas disable")
            self.spb.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
    def test_saasoptimizationtabRefresh(self):
        self.reportRefreshTemp(config_req=False)
