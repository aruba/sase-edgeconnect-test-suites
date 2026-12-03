import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8172_69054
]
class TestUpgradeToLatestFrom8172_69054(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41108:Upgrade from previous version to current version -- <redacted-ip>_69054 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0332') + '_69054')

    def test_UpgradeToLatestFrom8172_69054(self):
        self.systemVxoaUpgradeOnlyCliTemp()