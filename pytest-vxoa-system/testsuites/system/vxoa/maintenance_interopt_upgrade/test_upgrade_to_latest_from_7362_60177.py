import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom7362_60177,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom7362_60177(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41087:Upgrade from previous version to current version -- <redacted-ip>_60177 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0257') + '_60177')
    
    def test_UpgradeToLatestFrom7362_60177(self):
        self.systemVxoaUpgradeOnlyCliTemp()