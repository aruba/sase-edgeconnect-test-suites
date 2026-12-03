import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8193_74197
]
class TestUpgradeToLatestFrom8193_74197(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-47688: Upgrade from previous version to current version -- <redacted-ip>_74197 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0358') + '_74197')

    def test_UpgradeToLatestFrom8193_74197(self):
        self.systemVxoaUpgradeOnlyCliTemp()