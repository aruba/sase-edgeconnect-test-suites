import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81710_71570
]
class TestUpgradeToLatestFrom81710_71570(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-44540:Upgrade from previous version to current version -- <redacted-ip>_71570 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0340') + '_71570')

    def test_UpgradeToLatestFrom81710_71570(self):
        self.systemVxoaUpgradeOnlyCliTemp()