import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8157_68363,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8157_68363(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-39726:Interoperability -- <redacted-ip>_68363 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0317') + '_68363')
    
    def test_InteropUpgradeToSpecificVersionFrom8157_68363(self):
        self.systemVxoaUpgradeInteropCliTemp()
