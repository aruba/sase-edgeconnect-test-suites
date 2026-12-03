import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8043_61492,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom8043_61492(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41472:Upgrade from previous version to current version -- <redacted-ip>_61492 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0279') + '_61492')
    
    def test_UpgradeToLatestFrom8043_61492(self):
        self.systemVxoaUpgradeOnlyCliTemp()