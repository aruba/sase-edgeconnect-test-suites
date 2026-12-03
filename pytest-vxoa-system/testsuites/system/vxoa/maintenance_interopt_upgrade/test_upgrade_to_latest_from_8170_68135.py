import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8170_68135
]
class TestUpgradeToLatestFrom8170_68135(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41106:Upgrade from previous version to current version -- <redacted-ip>_68135 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0330') + '_68135')

    def test_UpgradeToLatestFrom8170_68135(self):
        self.systemVxoaUpgradeOnlyCliTemp()