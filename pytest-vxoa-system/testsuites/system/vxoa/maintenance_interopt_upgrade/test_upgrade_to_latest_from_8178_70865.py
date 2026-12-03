import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8178_70865
]
class TestUpgradeToLatestFrom8178_70865(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-44254:Upgrade from previous version to current version -- <redacted-ip>_70865 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0338') + '_70865')

    def test_UpgradeToLatestFrom8178_70865(self):
        self.systemVxoaUpgradeOnlyCliTemp()
