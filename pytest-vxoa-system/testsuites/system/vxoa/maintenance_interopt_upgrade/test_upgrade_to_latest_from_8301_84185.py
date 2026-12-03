import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8301_84185
]
class TestUpgradeToLatestFrom8301_84185(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-52438: Upgrade from previous version to current version -- <redacted-ip>_84185 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0370') + '_84185')

    def test_UpgradeToLatestFrom8301_84185(self):
        self.systemVxoaUpgradeOnlyCliTemp()