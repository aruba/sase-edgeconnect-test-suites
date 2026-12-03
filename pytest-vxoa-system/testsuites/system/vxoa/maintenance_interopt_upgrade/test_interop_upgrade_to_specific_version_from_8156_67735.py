import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8156_67735,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8156_67735(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-39725:Interoperability -- <redacted-ip>_67735 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0316') + '_67735')
    
    def test_InteropUpgradeToSpecificVersionFrom8156_67735(self):
        self.systemVxoaUpgradeInteropCliTemp()
