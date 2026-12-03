import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8160_67090,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8160_67090(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-39727:Interoperability -- <redacted-ip>_67090 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0329') + '_67090')
    
    def test_InteropUpgradeToSpecificVersionFrom8160_67090(self):
        self.systemVxoaUpgradeInteropCliTemp()
