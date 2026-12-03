import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81718_76283
]
class TestInteropUpgradeToSpecificVersionFrom81718_76283(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-52725: Interoperability -- <redacted-ip>_76283 to specific version
    author: jiel
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0348') + '_76283')

    def test_InteropUpgradeToSpecificVersionFrom81718_76283(self):
        self.systemVxoaUpgradeInteropCliTemp()
