import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8144_63992,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8144_63992(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-28249:Interoperability -- <redacted-ip>_63992 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0298') + '_63992')
    
    def test_InteropUpgradeToSpecificVersionFrom8144_63992(self):
        self.systemVxoaUpgradeInteropCliTemp()
