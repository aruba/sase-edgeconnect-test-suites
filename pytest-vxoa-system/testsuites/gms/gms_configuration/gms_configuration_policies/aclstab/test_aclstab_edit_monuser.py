import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.aclstab,
    pytest.mark.test_aclstab_edit_monuser
]
class TestACLSTabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify the Edit dialog is not displayed in "Access Lists" tab with monuser
    author: zzhou
    """
    def init(self):
        self.report = ACLSTab()
        
    def test_ACLSTabEditMonuser(self):
        self.reportEditMonUserTemp()
