import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81718_76283
]
class TestUpgradeToLatestFrom81718_76283(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-52727: Upgrade from previous version to current version -- <redacted-ip>_76283 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0348') + '_76283')

    def test_UpgradeToLatestFrom81718_76283(self):
        self.systemVxoaUpgradeOnlyCliTemp()