import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8146_65127,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8146_65127(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-28244:Interoperability -- <redacted-ip>_65127 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0300') + '_65127')
    
    def test_InteropUpgradeToSpecificVersionFrom8146_65127(self):
        self.systemVxoaUpgradeInteropCliTemp()
