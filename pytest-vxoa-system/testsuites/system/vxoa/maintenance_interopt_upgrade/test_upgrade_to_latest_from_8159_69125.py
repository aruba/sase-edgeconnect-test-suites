import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8159_69125,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom8159_69125(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-43365:Upgrade from previous version to current version -- <redacted-ip>_69125 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0319') + '_69125')

    def test_UpgradeToLatestFrom8159_69125(self):
        self.systemVxoaUpgradeOnlyCliTemp()