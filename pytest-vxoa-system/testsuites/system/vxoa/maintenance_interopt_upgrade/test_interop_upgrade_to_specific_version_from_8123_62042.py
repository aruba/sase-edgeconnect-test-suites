import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8123_62042,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8123_62042(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    vxoa-4164:Interoperability -- <redacted-ip>_62042 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0292') + '_62042')
    
    def test_InteropUpgradeToSpecificVersionFrom8123_62042(self):
        self.systemVxoaUpgradeInteropCliTemp()
