import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8147_65397,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8147_65397(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-28243:Interoperability -- <redacted-ip>_65397 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0301') + '_65397')
    
    def test_InteropUpgradeToSpecificVersionFrom8147_65397(self):
        self.systemVxoaUpgradeInteropCliTemp()
