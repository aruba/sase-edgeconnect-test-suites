import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom7380_61034,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom7380_61034(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-41069: Interoperability -- <redacted-ip>_61034 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0260') + '_61034')
    
    def test_InteropUpgradeToSpecificVersionFrom7380_61034(self):
        self.systemVxoaUpgradeInteropCliTemp()