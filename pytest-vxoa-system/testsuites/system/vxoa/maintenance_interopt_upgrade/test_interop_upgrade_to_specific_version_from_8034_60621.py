import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8034_60621,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8034_60621(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    vxoa-4159:Interoperability -- <redacted-ip>_60621 to specific version
    author: jiel
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0276') + '_60621')
    
    def test_InteropUpgradeToSpecificVersionFrom8034_60621(self):
        self.systemVxoaUpgradeInteropCliTemp()
