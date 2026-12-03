import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.ipslatab,
    pytest.mark.TestIpslatabRefresh
]
class TestIpslatabRefresh(ReportRefreshTemp,unittest.TestCase):
    """
    GMS-10610: Verify correct data will be displayed when clicking "Refresh" button.
    author: yizhang
    """
    def init(self):
        self.report = IpslaTab()
    
    def before(self):
        self.cmds = self.drive_data['cmds']
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        for sess in self.spsessions:
            deleteIpslaRules(sess)
            list(map(lambda x: sess.execute(x), self.cmds))
            sess.close()
    
    def getUIReport(self):
        self.ui_rep = self.report.tb.data(columns=list(self.report.be.dict_filter(self.report.el,['table edit', 'table up_stats', 'table down_stats']).values()), included=False)
    
    def test_IpslatabRefresh(self):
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
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            list(map(lambda x: deleteIpslaRules(x), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
            Sel().quit()

