import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8141_63240,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8141_63240(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-28252:Interoperability -- <redacted-ip>_63240 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0295') + '_63240')
    
    def test_InteropUpgradeToSpecificVersionFrom8141_63240(self):
        self.systemVxoaUpgradeInteropCliTemp()
