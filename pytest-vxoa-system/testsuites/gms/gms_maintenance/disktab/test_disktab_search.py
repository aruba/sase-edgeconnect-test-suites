import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.disktab,
    pytest.mark.TestDisktabSearch
]
class TestDiskTabSearch(ReportSearchTemp, unittest.TestCase):
    """
    Verify the search function in Disks Management tab works correctly.
    author: yizhang
    """
    def init(self):
        self.report = DiskTab()
        
    def test_disktabSearch(self):
        self.reportSearchTemp()
