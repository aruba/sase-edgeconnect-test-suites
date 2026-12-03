import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom62130_56803,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom62130_56803(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41080:Upgrade from previous version to current version -- <redacted-ip>_56803 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0217') + '_56803')
    
    def test_UpgradeToLatestFrom62130_56803(self):
        self.systemVxoaUpgradeOnlyCliTemp()