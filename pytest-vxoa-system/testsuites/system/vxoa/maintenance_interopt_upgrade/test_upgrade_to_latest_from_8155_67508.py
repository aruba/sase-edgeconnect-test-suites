import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8155_67508,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom8155_67508(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41102:Upgrade from previous version to current version -- <redacted-ip>_67508 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0315') + '_67508')

    def test_UpgradeToLatestFrom8155_67508(self):
        self.systemVxoaUpgradeOnlyCliTemp()