import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_TunnelstabExport
]
class TestTunnelsTabExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button---Tunnels Tab.
    author: bdong
    """
    def init(self):
        self.report = TunnelsTab()
        self.file_name = 'tunnelsReport-%m-%d-%Y.csv'
        self.columns = ([self.report.el['table hdr_adv_opt'], self.report.el['table edit'], self.report.el['table hdr_uptime'], '', self.report.el['table traceroute']], False)
        
    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        for data in self.act_data:
            for d1 in data:
                if ' - ' in d1:
                    data[data.index(d1)] = d1.lower()
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))
        
    def test_TunnelsTabExport(self):
        self.reportExportTemp()
