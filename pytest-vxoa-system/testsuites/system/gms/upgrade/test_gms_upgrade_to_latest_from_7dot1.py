import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_gms_upgrade,
    pytest.mark.upgrade,
    pytest.mark.TestGmsUpgradeToLatestFrom7dot1
]
class TestGmsUpgradeToLatestFrom7dot1(SystemGmsUpgradeOnlyCliTemp, unittest.TestCase):
    """
    vxoa-3112:Upgrade GMS from an earlier version to the latest one -- 7.1 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = '7.1'
    
    def test_GmsUpgradeToLatestFrom7dot1(self):
        self.systemGmsUpgradeOnlyCliTemp()

