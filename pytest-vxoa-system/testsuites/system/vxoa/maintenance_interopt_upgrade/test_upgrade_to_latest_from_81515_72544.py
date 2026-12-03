import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81515_72544,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom81515_72544(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-46280: Upgrade from previous version to current version -- <redacted-ip>_72544 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0325') + '_72544')

    def test_UpgradeToLatestFrom81515_72544(self):
        self.systemVxoaUpgradeOnlyCliTemp()