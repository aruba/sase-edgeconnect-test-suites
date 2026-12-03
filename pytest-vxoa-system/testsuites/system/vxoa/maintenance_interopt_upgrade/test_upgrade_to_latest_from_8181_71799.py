import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8181_71799,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom8181_71799(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-45092:Upgrade from previous version to current version -- <redacted-ip>_71799 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0353') + '_71799')

    def test_UpgradeToLatestFrom8181_71799(self):
        self.systemVxoaUpgradeOnlyCliTemp()