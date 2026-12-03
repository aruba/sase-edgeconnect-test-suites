import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8175_70250
]
class TestUpgradeToLatestFrom8175_70250(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-44076:Upgrade from previous version to current version -- <redacted-ip>_70250 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0335') + '_70250')

    def test_UpgradeToLatestFrom8175_70250(self):
        self.systemVxoaUpgradeOnlyCliTemp()