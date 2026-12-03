import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8194_75762
]
class TestUpgradeToLatestFrom8194_75762(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-48981: Upgrade from previous version to current version -- <redacted-ip>_75762 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0359') + '_75762')

    def test_UpgradeToLatestFrom8194_75762(self):
        self.systemVxoaUpgradeOnlyCliTemp()