import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8140_62991,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8140_62991(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-28253:Interoperability -- <redacted-ip>_62991 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0294') + '_62991')
    
    def test_InteropUpgradeToSpecificVersionFrom8140_62991(self):
        self.systemVxoaUpgradeInteropCliTemp()
