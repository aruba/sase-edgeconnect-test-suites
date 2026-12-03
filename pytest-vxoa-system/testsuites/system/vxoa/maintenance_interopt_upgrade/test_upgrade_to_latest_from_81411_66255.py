import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81411_66255,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom81411_66255(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41095:Upgrade from previous version to current version -- <redacted-ip>_66255 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0305') + '_66255')

    def test_UpgradeToLatestFrom81411_66255(self):
        self.systemVxoaUpgradeOnlyCliTemp()