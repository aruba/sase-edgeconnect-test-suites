import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_basic_edit_monuser
]
class TestNatpolicyTabBasicEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in Nat policies on Basic page
    author: zzhou
    """
    def init(self):
        self.report = NatpolicyTab(True)
       
    def before(self):
        self.report.be.button(ui_name=self.report.el['button def_basic']).click()
         
    def test_NatpolicyTabBasicMonuser(self):
        self.reportEditMonUserTemp()
