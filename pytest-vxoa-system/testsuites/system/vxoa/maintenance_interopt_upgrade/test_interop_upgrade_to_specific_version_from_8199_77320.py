import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8199_77320
]
class TestInteropUpgradeToSpecificVersionFrom8199_77320(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-52724: Interoperability -- <redacted-ip>_77320 to specific version
    author: jiel
    """

    def init(self):
        self.test_version = (lab_credentials.get('ip_0364') + '_77320')

    def test_InteropUpgradeToSpecificVersionFrom8199_77320(self):
        self.systemVxoaUpgradeInteropCliTemp()
