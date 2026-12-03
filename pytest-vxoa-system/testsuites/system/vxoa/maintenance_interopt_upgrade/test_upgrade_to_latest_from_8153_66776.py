import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8153_66776,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom8153_66776(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41100:Upgrade from previous version to current version -- <redacted-ip>_66776 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0313') + '_66776')

    def test_UpgradeToLatestFrom8153_66776(self):
        self.systemVxoaUpgradeOnlyCliTemp()