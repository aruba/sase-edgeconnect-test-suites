import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom7352_59053,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom7352_59053(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41086:Upgrade from previous version to current version -- <redacted-ip>_59053 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0255') + '_59053')
    
    def test_UpgradeToLatestFrom7352_59053(self):
        self.systemVxoaUpgradeOnlyCliTemp()