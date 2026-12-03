import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81517_73567,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom81517_73567(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-46983: Upgrade from previous version to current version -- <redacted-ip>_73567 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0327') + '_73567')

    def test_UpgradeToLatestFrom81517_73567(self):
        self.systemVxoaUpgradeOnlyCliTemp()