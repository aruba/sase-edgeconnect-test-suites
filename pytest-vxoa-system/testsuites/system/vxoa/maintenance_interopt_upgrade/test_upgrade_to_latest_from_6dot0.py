import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestUpgradeToLatestFrom6dot0,
    pytest.mark.skip()
]
class TestUpgradeToLatestFrom6dot0(SystemVxoaUpgradeOnlyCliTemp, TestCase):
    """
    vxoa-3110:Upgrade from previous version to current version -- 6.0 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0172') + '_45885')
    
    def test_UpgradeToLatestFrom6dot0(self):
        self.systemVxoaUpgradeOnlyCliTemp()
