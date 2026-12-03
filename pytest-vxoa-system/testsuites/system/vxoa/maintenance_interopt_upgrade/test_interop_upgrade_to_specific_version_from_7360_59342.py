import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom7360_59342,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom7360_59342(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-41067: Interoperability -- <redacted-ip>_59342 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0256') + '_59342')
    
    def test_InteropUpgradeToSpecificVersionFrom7360_59342(self):
        self.systemVxoaUpgradeInteropCliTemp()
