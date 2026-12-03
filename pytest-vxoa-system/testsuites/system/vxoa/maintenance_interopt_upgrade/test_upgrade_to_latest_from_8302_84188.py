import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8302_84188
]
class TestUpgradeToLatestFrom8302_84188(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-52661: Upgrade from previous version to current version -- <redacted-ip>_84188 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0371') + '_84188')

    def test_UpgradeToLatestFrom8302_84188(self):
        self.systemVxoaUpgradeOnlyCliTemp()