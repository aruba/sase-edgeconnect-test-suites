import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8052_61824,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8052_61824(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    vxoa-4161:Interoperability -- <redacted-ip>_61824 to specific version
    author: jiel
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0281') + '_61824')
    
    def test_InteropUpgradeToSpecificVersionFrom8052_61824(self):
        self.systemVxoaUpgradeInteropCliTemp()
