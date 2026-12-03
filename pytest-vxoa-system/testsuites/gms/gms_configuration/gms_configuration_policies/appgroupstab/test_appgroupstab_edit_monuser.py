import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.appgroupstab,
    pytest.mark.test_appgroupstab_edit_monuser
]
class TestAppGroupsTabEditMonuser(ReportEditMonUserTemp,unittest.TestCase):
    """
    Verify tthe Edit dialog is not displayed in Application Groups tab with monuser
    author: zzhou
    """
    def init(self):
        self.report = AppGroupsTab()
        
    def test_appGroupsTabMonuser(self):
        self.reportEditMonUserTemp()
