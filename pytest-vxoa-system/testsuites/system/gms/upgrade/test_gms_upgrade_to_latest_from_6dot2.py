import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_gms_upgrade,
    pytest.mark.upgrade,
    pytest.mark.TestGmsUpgradeToLatestFrom6dot2
]
class TestGmsUpgradeToLatestFrom6dot2(SystemGmsUpgradeOnlyCliTemp, unittest.TestCase):
    """
    vxoa-3112:Upgrade GMS from an earlier version to the latest one -- 6.2 to latest
    author: yizhang
    """
    def init(self):
        self.test_version = '6.2'
    
    def test_GmsUpgradeToLatestFrom6dot2(self):
        self.systemGmsUpgradeOnlyCliTemp()
