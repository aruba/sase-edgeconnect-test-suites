import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.routepolicytab,
    pytest.mark.test_routepolicytab_edit_monuser
]
class TestRoutePolicyTabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in Route Policy tab with monuser
    author: zzhou
    """
    def init(self):
        self.report = RoutePolicyTab()
        
    def test_RoutePolicyTabEditMonuser(self):
        self.reportEditMonUserTemp()
