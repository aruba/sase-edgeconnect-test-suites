import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8177_70649
]
class TestUpgradeToLatestFrom8177_70649(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-44078:Upgrade from previous version to current version -- <redacted-ip>_70649 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0337') + '_70649')

    def test_UpgradeToLatestFrom8177_70649(self):
        self.systemVxoaUpgradeOnlyCliTemp()