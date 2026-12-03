import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom7371_61107,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom7371_61107(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41088:Upgrade from previous version to current version -- <redacted-ip>_61107 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0259') + '_61107')
    
    def test_UpgradeToLatestFrom7371_61107(self):
        self.systemVxoaUpgradeOnlyCliTemp()