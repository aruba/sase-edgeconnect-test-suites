import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81414_67533,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81414_67533(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-39721: Interoperability -- <redacted-ip>_67533 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0308') + '_67533')
    
    def test_InteropUpgradeToSpecificVersionFrom81414_67533(self):
        self.systemVxoaUpgradeInteropCliTemp()
