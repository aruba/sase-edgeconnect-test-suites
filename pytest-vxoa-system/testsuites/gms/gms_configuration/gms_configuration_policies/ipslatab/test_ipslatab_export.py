import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.ipslatab,
    pytest.mark.TestIpslatabExport
]
class TestIpslatabExport(ReportExportTemp,unittest.TestCase):
    """
    GMS-10599: Verify correct data will be exported when clicking "Export" button.
    author: yizhang
    """
    def init(self):
        self.report = IpslaTab()
        self.file_name = 'IPSLAReport-%m-%d-%Y.csv'
        self.file_title = 'IP SLA Report'
        self.columns = ([self.report.el['table edit'], self.report.el['table up_stats'], self.report.el['table down_stats']], False)
    
    def before(self):
        self.cmds = self.drive_data['cmds']
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        for sess in self.spsessions:
            deleteIpslaRules(sess)
            list(map(lambda x: sess.execute(x), self.cmds))
        
    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))
        
    def test_IpslatabExport(self):
        self.reportExportTemp()
        
    def tearDown(self):
        try:
            self.sel_session.execute(self.rm_downloads)
            self.sel_session.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            list(map(lambda x: deleteIpslaRules(x), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
            Sel().quit()
