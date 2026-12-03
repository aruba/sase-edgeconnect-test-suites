import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81410_65996,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom81410_65996(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41094:Upgrade from previous version to current version -- <redacted-ip>_65996 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0304') + '_65996')

    def test_UpgradeToLatestFrom81410_65996(self):
        self.systemVxoaUpgradeOnlyCliTemp()