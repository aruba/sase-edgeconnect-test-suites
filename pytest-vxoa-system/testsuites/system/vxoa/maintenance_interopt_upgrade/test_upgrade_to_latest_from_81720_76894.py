import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81720_76894
]
class TestUpgradeToLatestFrom81720_76894(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-52741: Upgrade from previous version to current version -- <redacted-ip>_76894 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0350') + '_76894')

    def test_UpgradeToLatestFrom81720_76894(self):
        self.systemVxoaUpgradeOnlyCliTemp()