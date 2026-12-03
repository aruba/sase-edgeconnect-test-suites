import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8080_63501,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8080_63501(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-41072: Interoperability -- <redacted-ip>_63501 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0284') + '_63501')
    
    def test_InteropUpgradeToSpecificVersionFrom8080_63501(self):
        self.systemVxoaUpgradeInteropCliTemp()