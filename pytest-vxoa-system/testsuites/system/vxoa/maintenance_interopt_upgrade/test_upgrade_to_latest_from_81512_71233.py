import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81512_71233,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom81512_71233(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    :Upgrade from previous version to current version -- <redacted-ip>_71233 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0322') + '_71233')

    def test_UpgradeToLatestFrom81512_71233(self):
        self.systemVxoaUpgradeOnlyCliTemp()