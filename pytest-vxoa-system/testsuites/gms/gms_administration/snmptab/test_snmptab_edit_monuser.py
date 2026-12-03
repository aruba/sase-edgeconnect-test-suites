import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.snmptab,
    pytest.mark.test_snmptab_edit_monuser
]
class TestSNMPTabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in Snmp Tab
    author: zzhou
    """
    def init(self):
        self.report = SNMPTab()
        
    def test_SNMPTabEditMonuser(self):
        self.reportEditMonUserTemp()
