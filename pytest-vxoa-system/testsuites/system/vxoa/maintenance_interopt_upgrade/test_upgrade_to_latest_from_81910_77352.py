import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81910_77352
]
class TestUpgradeToLatestFrom81910_77352(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-52440: Upgrade from previous version to current version -- <redacted-ip>_77352 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0365') + '_77352')

    def test_UpgradeToLatestFrom81910_77352(self):
        self.systemVxoaUpgradeOnlyCliTemp()