import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.dnstab,
    pytest.mark.test_dnstab_edit_monuser
]
class TestDnstabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in dns tab
    author: zzhou
    """
    def init(self):
        self.report = DnsTab()
        
    def test_DnstabEditMonuser(self):
        self.reportEditMonUserTemp()
