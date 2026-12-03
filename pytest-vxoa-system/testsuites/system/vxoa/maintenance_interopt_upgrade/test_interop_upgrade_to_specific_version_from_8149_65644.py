import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8149_65644,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8149_65644(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-28226:Interoperability -- <redacted-ip>_65644 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0303') + '_65644')
    
    def test_InteropUpgradeToSpecificVersionFrom8149_65644(self):
        self.systemVxoaUpgradeInteropCliTemp()
