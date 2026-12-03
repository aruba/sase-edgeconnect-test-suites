import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.licensetab,
    pytest.mark.test_licensetab_edit_monuser
]
class TestLicensetabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed inLicense tab
    author: zzhou
    """
    def init(self):
        self.report = Licensestab()

    def test_licensetabEditMonuser(self):
        self.reportEditMonUserTemp()
        
