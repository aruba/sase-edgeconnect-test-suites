import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8190_72466
]
class TestUpgradeToLatestFrom8190_72466(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-46286: Upgrade from previous version to current version -- <redacted-ip>_72466 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0355') + '_72466')

    def test_UpgradeToLatestFrom8190_72466(self):
        self.systemVxoaUpgradeOnlyCliTemp()