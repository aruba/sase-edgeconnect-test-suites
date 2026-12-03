import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81713_72495
]
class TestUpgradeToLatestFrom81713_72495(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-46281: Upgrade from previous version to current version -- <redacted-ip>_72495 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0343') + '_72495')

    def test_UpgradeToLatestFrom81713_72495(self):
        self.systemVxoaUpgradeOnlyCliTemp()