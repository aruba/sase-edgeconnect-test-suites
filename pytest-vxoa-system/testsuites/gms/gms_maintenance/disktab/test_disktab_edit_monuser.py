import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.disktab,
    pytest.mark.test_disktab_edit_monuser
]
class TestDiskTabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in disk management tab
    author: zzhou
    """
    def init(self):
        self.report = DiskTab()
        
    def test_DiskTabEditMonuser(self):
        self.reportEditMonUserTemp()
