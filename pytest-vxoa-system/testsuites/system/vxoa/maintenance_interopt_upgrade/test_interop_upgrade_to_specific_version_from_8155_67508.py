import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8155_67508,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8155_67508(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-39724:Interoperability -- <redacted-ip>_67508 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0315') + '_67508')
    
    def test_InteropUpgradeToSpecificVersionFrom8155_67508(self):
        self.systemVxoaUpgradeInteropCliTemp()
