import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.saasoptimizationtab,
    pytest.mark.test_saasoptimizationtab_edit_monuser
]
class TestSaasoptimizationTabEditMOnuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in SaaS Optimization Tab tab.
    author: zzhou
    """
    def init(self):
        self.report = SaasoptimizationTab()
        
    def test_SaasoptimizationTabEditMonuser(self):
        self.reportEditMonUserTemp()
