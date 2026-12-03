import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8158_68641,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom8158_68641(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41105:Upgrade from previous version to current version -- <redacted-ip>_68641 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0318') + '_68641')

    def test_UpgradeToLatestFrom8158_68641(self):
        self.systemVxoaUpgradeOnlyCliTemp()