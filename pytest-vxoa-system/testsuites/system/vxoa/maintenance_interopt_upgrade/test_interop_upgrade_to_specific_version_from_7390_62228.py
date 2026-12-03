import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom7390_62228,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom7390_62228(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-41070: Interoperability -- <redacted-ip>_62228 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0262') + '_62228')
    
    def test_InteropUpgradeToSpecificVersionFrom7390_62228(self):
        self.systemVxoaUpgradeInteropCliTemp()