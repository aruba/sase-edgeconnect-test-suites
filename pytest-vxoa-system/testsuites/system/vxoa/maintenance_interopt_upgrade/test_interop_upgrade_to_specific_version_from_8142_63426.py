import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8142_63426,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8142_63426(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-28251:Interoperability -- <redacted-ip>_63426 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0296') + '_63426')
    
    def test_InteropUpgradeToSpecificVersionFrom8142_63426(self):
        self.systemVxoaUpgradeInteropCliTemp()
