import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8174_69966
]
class TestUpgradeToLatestFrom8174_69966(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-43566:Upgrade from previous version to current version -- <redacted-ip>_69966 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0334') + '_69966')

    def test_UpgradeToLatestFrom8174_69966(self):
        self.systemVxoaUpgradeOnlyCliTemp()