import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81518_73764,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom81518_73764(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-48982: Upgrade from previous version to current version -- <redacted-ip>_73764 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0328') + '_73764')

    def test_UpgradeToLatestFrom81518_73764(self):
        self.systemVxoaUpgradeOnlyCliTemp()