import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.interfacetab,
    pytest.mark.test_interfacetab_edit_monuser
]
class TestInterfaceTabEditMonuser(ReportEditMonUserTemp, unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in interface tab
    author: zzhou
    """
    def init(self):
        self.report = InterfaceTab()
    
    def test_interfaceTabEditMonuser(self):
        self.reportEditMonUserTemp()
