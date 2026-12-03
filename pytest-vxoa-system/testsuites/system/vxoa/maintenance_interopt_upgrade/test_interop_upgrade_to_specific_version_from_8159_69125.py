import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8159_69125,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8159_69125(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-42135:Interoperability -- <redacted-ip>_69125 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0319') + '_69125')
    
    def test_InteropUpgradeToSpecificVersionFrom8159_69125(self):
        self.systemVxoaUpgradeInteropCliTemp()