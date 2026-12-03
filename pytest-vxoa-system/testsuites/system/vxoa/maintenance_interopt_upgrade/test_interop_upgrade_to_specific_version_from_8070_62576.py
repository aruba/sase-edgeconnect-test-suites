import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8070_62576,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8070_62576(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-41071: Interoperability -- <redacted-ip>_62576 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0283') + '_62576')
    
    def test_InteropUpgradeToSpecificVersionFrom8070_62576(self):
        self.systemVxoaUpgradeInteropCliTemp()