import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.upgrade_only,
    pytest.mark.TestUpgradeToLatestFrom7383_61699,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom7383_61699(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    VXOA-41089:Upgrade from previous version to current version -- <redacted-ip>_61699 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0261') + '_61699')
    
    def test_UpgradeToLatestFrom7383_61699(self):
        self.systemVxoaUpgradeOnlyCliTemp()