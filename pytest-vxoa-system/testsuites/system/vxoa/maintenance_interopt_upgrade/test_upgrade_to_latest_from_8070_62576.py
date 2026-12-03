import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom8070_62576,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom8070_62576(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41475:Upgrade from previous version to current version -- <redacted-ip>_62576 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0283') + '_62576')

    def test_UpgradeToLatestFrom8070_62576(self):
        self.systemVxoaUpgradeOnlyCliTemp()