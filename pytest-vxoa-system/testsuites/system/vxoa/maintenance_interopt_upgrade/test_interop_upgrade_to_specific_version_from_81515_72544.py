import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81515_72544,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81515_72544(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-46279: Interoperability -- <redacted-ip>_72544 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0325') + '_72544')

    def test_InteropUpgradeToSpecificVersionFrom81515_72544(self):
        self.systemVxoaUpgradeInteropCliTemp()
