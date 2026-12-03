import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.disktab,
    pytest.mark.TestDiskTabSelectAppliances
]
class TestDiskTabSelectAppliances(ReportSelAppliancesTemp, unittest.TestCase):
    """
    Verify disks report is correct when we select different appliances.
    author: wchen
    """
    def init(self):
        self.report = DiskTab()

    def test_DiskTabSelectAppliances(self):
        self.reportSelAppliancesTemp()
