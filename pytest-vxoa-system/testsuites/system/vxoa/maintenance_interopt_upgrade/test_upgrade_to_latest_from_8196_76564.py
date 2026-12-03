import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8196_76564
]
class TestUpgradeToLatestFrom8196_76564(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-52434: Upgrade from previous version to current version -- <redacted-ip>_76564 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0361') + '_76564')

    def test_UpgradeToLatestFrom8196_76564(self):
        self.systemVxoaUpgradeOnlyCliTemp()