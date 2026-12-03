import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8060_61853,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8060_61853(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    vxoa-4167:Interoperability -- <redacted-ip>_61853 to specific version
    author: jiel
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0282') + '_61853')
    
    def test_InteropUpgradeToSpecificVersionFrom8060_61853(self):
        self.systemVxoaUpgradeInteropCliTemp()
