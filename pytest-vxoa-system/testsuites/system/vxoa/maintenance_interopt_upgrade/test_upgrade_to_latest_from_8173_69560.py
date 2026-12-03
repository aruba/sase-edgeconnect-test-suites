import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8173_69560
]
class TestUpgradeToLatestFrom8173_69560(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-43366:Upgrade from previous version to current version -- <redacted-ip>_69560 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0333') + '_69560')

    def test_UpgradeToLatestFrom8173_69560(self):
        self.systemVxoaUpgradeOnlyCliTemp()