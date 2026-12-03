import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8152_65953,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8152_65953(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-30750:Interoperability -- <redacted-ip>_65953 to specific version
    author: jli
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0312') + '_65953')
    
    def test_InteropUpgradeToSpecificVersionFrom8152_65953(self):
        self.systemVxoaUpgradeInteropCliTemp()
