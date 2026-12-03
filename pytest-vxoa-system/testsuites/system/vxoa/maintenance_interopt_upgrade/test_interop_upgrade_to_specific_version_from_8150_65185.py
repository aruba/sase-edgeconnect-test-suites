import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8150_65185,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8150_65185(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-28227:Interoperability -- <redacted-ip>_65185 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0310') + '_65185')
    
    def test_InteropUpgradeToSpecificVersionFrom8150_65185(self):
        self.systemVxoaUpgradeInteropCliTemp()
