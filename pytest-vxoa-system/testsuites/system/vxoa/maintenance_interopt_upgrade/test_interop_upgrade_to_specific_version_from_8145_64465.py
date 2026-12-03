import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8145_64465,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8145_64465(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-28248:Interoperability -- <redacted-ip>_64465 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0299') + '_64465')
    
    def test_InteropUpgradeToSpecificVersionFrom8145_64465(self):
        self.systemVxoaUpgradeInteropCliTemp()
