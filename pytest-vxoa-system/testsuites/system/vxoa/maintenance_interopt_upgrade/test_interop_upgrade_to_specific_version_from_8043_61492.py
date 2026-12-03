import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8043_61492,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8043_61492(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    vxoa-4160:Interoperability -- <redacted-ip>_61492 to specific version
    author: jiel
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0279') + '_61492')
    
    def test_InteropUpgradeToSpecificVersionFrom8043_61492(self):
        self.systemVxoaUpgradeInteropCliTemp()
