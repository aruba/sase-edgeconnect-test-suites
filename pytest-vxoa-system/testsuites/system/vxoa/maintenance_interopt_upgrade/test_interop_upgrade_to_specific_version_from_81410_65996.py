import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81410_65996,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81410_65996(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-30746:Interoperability -- <redacted-ip>_65996 to specific version
    author: jli
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0304') + '_65996')
    
    def test_InteropUpgradeToSpecificVersionFrom81410_65996(self):
        self.systemVxoaUpgradeInteropCliTemp()
