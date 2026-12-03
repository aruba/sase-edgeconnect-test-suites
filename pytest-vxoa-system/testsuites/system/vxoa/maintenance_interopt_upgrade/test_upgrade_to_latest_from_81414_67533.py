import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81414_67533,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom81414_67533(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41098:Upgrade from previous version to current version -- <redacted-ip>_67533 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0308') + '_67533')

    def test_UpgradeToLatestFrom81414_67533(self):
        self.systemVxoaUpgradeOnlyCliTemp()