import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8052_61824,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom8052_61824(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41473:Upgrade from previous version to current version -- <redacted-ip>_61824 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0281') + '_61824')
    
    def test_UpgradeToLatestFrom8052_61824(self):
        self.systemVxoaUpgradeOnlyCliTemp()