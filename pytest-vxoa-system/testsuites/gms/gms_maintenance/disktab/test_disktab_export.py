import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.disktab,
    pytest.mark.test_disktab_export
]
class TestDiskTabExport(ReportExportTemp, unittest.TestCase):
    """
    Verify disks exported report is correct.
    author: rwei
    """
    def init(self):
        self.report = DiskTab()
        self.file_name = 'diskManagementReport-%m-%d-%Y.csv'
        self.columns = ([self.report.el['table edit'], self.report.el['table smart_data']], False)

    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))

    def test_DiskTabExport(self):
        self.reportExportTemp()
