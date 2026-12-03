import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.datetimetab,
    pytest.mark.test_datetimetab_edit_monuser
]
class TestDateTimeTabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in DateTime tab
    author: zzhou
    """
    def init(self):
        self.report = DateTimeTab()
        
    def test_DateTimeTabEditMonuser(self):
        self.reportEditMonUserTemp()
