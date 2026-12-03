import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.pppoetab,
    pytest.mark.test_pppoe_tab_edit_monuser
]
class TestPppoetabEditMonuser(ReportEditMonUserTemp, unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in "PPPoE" tab
    author: llei
    """
    def init(self):
        self.report = Pppoetab()
    
    def test_pppoeTabEditMonuser(self):
        self.reportEditMonUserTemp()
