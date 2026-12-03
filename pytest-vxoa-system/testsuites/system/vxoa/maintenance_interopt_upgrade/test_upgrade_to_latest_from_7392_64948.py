import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom7392_64948,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom7392_64948(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41090:Upgrade from previous version to current version -- <redacted-ip>_64948 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0263') + '_64948')
    
    def test_UpgradeToLatestFrom7392_64948(self):
        self.systemVxoaUpgradeOnlyCliTemp()