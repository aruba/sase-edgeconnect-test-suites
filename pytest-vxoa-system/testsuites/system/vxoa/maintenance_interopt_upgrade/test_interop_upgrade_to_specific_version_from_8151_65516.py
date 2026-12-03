import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8151_65516,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8151_65516(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-30749:Interoperability -- <redacted-ip>_65516 to specific version
    author: jli
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0311') + '_65516')
    
    def test_InteropUpgradeToSpecificVersionFrom8151_65516(self):
        self.systemVxoaUpgradeInteropCliTemp()
