import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81517_73567,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81517_73567(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-46979: Interoperability -- <redacted-ip>_73567 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0327') + '_73567')

    def test_InteropUpgradeToSpecificVersionFrom81517_73567(self):
        self.systemVxoaUpgradeInteropCliTemp()
