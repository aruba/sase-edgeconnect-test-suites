import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81716_74070
]
class TestUpgradeToLatestFrom81716_74070(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-47686: Upgrade from previous version to current version -- <redacted-ip>_74070 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0346') + '_74070')

    def test_UpgradeToLatestFrom81716_74070(self):
        self.systemVxoaUpgradeOnlyCliTemp()