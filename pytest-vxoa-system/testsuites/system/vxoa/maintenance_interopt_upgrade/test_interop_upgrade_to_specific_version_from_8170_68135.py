import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8170_68135
]
class TestInteropUpgradeToSpecificVersionFrom8170_68135(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-39728:Interoperability -- <redacted-ip>_68135 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0330') + '_68135')
    
    def test_InteropUpgradeToSpecificVersionFrom8170_68135(self):
        self.systemVxoaUpgradeInteropCliTemp()
