import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.loggingtab,
    pytest.mark.test_loggingtab_edit_monuser
]
class TestLoggingtabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in logging Tab
    author: zzhou
    """
    def init(self):
        self.report = LoggingTab()
        
    def test_LoggingtabEditMonuser(self):
        self.reportEditMonUserTemp()
