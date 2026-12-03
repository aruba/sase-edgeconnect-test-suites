import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81415_68731,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom81415_68731(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41099:Upgrade from previous version to current version -- <redacted-ip>_68731 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0309') + '_68731')

    def test_UpgradeToLatestFrom81415_68731(self):
        self.systemVxoaUpgradeOnlyCliTemp()