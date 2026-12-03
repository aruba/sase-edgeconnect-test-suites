import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8080_63501,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom8080_63501(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41476:Upgrade from previous version to current version -- <redacted-ip>_63501 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0284') + '_63501')

    def test_UpgradeToLatestFrom8080_63501(self):
        self.systemVxoaUpgradeOnlyCliTemp()