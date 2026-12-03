import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8143_63912,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8143_63912(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-28250:Interoperability -- <redacted-ip>_63912 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0297') + '_63912')
    
    def test_InteropUpgradeToSpecificVersionFrom8143_63912(self):
        self.systemVxoaUpgradeInteropCliTemp()
