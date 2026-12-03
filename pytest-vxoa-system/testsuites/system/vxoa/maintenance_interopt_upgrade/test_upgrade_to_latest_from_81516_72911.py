import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81516_72911,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom81516_72911(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-46982: Upgrade from previous version to current version -- <redacted-ip>_72911 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0326') + '_72911')

    def test_UpgradeToLatestFrom81516_72911(self):
        self.systemVxoaUpgradeOnlyCliTemp()