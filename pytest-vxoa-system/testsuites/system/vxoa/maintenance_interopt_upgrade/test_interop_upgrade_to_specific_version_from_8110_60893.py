import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8110_60893,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8110_60893(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    vxoa-4163:Interoperability -- <redacted-ip>_60893 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0290') + '_60893')
    
    def test_InteropUpgradeToSpecificVersionFrom8110_60893(self):
        self.systemVxoaUpgradeInteropCliTemp()
