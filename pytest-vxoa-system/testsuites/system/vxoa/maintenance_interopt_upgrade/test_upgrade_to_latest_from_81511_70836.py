import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81511_70836,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom81511_70836(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-44255:Upgrade from previous version to current version -- <redacted-ip>_70836 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0321') + '_70836')

    def test_UpgradeToLatestFrom81511_70836(self):
        self.systemVxoaUpgradeOnlyCliTemp()
