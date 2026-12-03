import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8090_65133,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8090_65133(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-41073: Interoperability -- <redacted-ip>_65133 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0285') + '_65133')
    
    def test_InteropUpgradeToSpecificVersionFrom8090_65133(self):
        self.systemVxoaUpgradeInteropCliTemp()