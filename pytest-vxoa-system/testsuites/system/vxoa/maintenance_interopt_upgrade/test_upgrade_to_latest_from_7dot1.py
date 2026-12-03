import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestUpgradeToLatestFrom7dot1,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom7dot1(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    vxoa-3110:Upgrade from previous version to current version -- 7.1 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0243') + '_56072')
    
    def test_UpgradeToLatestFrom7dot1(self):
        self.systemVxoaUpgradeOnlyCliTemp()
