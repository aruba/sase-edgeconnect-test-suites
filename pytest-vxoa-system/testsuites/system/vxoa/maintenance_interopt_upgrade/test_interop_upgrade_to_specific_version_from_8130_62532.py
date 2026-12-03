import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8130_62532,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8130_62532(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    vxoa-4165:Interoperability -- <redacted-ip>_62532 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0293') + '_62532')
    
    def test_InteropUpgradeToSpecificVersionFrom8130_62532(self):
        self.systemVxoaUpgradeInteropCliTemp()
