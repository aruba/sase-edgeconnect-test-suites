import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom81413_67344,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom81413_67344(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41097:Upgrade from previous version to current version -- <redacted-ip>_67344 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0307') + '_67344')

    def test_UpgradeToLatestFrom81413_67344(self):
        self.systemVxoaUpgradeOnlyCliTemp()