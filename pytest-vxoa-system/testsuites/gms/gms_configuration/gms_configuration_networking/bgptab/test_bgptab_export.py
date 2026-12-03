import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.bgptab,
    pytest.mark.test_bgptab_export
]
class TestBgpTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: zzhou
    """
    def init(self):
        self.report = BgpTab()
        self.file_name = 'BGPReport-%m-%d-%Y.csv'
        self.columns = ([self.report.el['table edit']], False)
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        
    def before(self):
        self.spsessions[0].execute(("bgp router-id " + lab_credentials.get('ip_0013')))
        self.spsessions[0].execute("bgp enable")
        self.spsessions[1].execute(("bgp router-id " + lab_credentials.get('ip_0013')))
        self.spsessions[1].execute("bgp enable")
        
    def restore(self):
        self.spsessions[0].execute("bgp disable")
        self.spsessions[0].execute(("bgp router-id 0.0.0.0"))
        self.spsessions[1].execute("bgp disable")
        self.spsessions[1].execute(("bgp router-id 0.0.0.0"))
        self.spsessions[0].close()
        self.spsessions[1].close()

    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        for data in self.exp_data:
            while True:
                if '' in data: data[data.index('')] = 'Show'
                else: break
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))
         
    def test_BgpTabExport(self):
        self.reportExportTemp()
