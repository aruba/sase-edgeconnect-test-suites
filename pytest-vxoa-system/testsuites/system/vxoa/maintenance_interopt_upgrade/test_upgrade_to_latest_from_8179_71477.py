import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8179_71477
]
class TestUpgradeToLatestFrom8179_71477(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-44539:Upgrade from previous version to current version -- <redacted-ip>_71477 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0339') + '_71477')

    def test_UpgradeToLatestFrom8179_71477(self):
        self.systemVxoaUpgradeOnlyCliTemp()