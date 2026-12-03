import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom7341_58273,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom7341_58273(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41084:Upgrade from previous version to current version -- <redacted-ip>_58273 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0253') + '_58273')
    
    def test_UpgradeToLatestFrom7341_58273(self):
        self.systemVxoaUpgradeOnlyCliTemp()