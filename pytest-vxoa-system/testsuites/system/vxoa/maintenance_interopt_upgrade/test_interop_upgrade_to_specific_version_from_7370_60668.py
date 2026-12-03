import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom7370_60668,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom7370_60668(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-41068: Interoperability -- <redacted-ip>_60668 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0258') + '_60668')
    
    def test_InteropUpgradeToSpecificVersionFrom7370_60668(self):
        self.systemVxoaUpgradeInteropCliTemp()