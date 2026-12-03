import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81715_73568
]
class TestUpgradeToLatestFrom81715_73568(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-46984: Upgrade from previous version to current version -- <redacted-ip>_73568 to latest
    author: yizhang
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0345') + '_73568')

    def test_UpgradeToLatestFrom81715_73568(self):
        self.systemVxoaUpgradeOnlyCliTemp()