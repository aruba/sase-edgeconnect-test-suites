import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8060_61853,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom8060_61853(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41474:Upgrade from previous version to current version -- <redacted-ip>_61853 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0282') + '_61853')

    def test_UpgradeToLatestFrom8060_61853(self):
        self.systemVxoaUpgradeOnlyCliTemp()