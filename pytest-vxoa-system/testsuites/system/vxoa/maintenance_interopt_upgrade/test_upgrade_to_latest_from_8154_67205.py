import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8154_67205,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom8154_67205(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41101:Upgrade from previous version to current version -- <redacted-ip>_67205 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0314') + '_67205')

    def test_UpgradeToLatestFrom8154_67205(self):
        self.systemVxoaUpgradeOnlyCliTemp()