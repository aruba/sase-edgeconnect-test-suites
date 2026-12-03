import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81721_77387
]
class TestUpgradeToLatestFrom81721_77387(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-52439: Upgrade from previous version to current version -- <redacted-ip>_77387 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0351') + '_77387')

    def test_UpgradeToLatestFrom81721_77387(self):
        self.systemVxoaUpgradeOnlyCliTemp()