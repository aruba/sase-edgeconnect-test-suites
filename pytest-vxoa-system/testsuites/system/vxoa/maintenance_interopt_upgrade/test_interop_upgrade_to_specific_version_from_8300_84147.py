import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8300_84147
]
class TestInteropUpgradeToSpecificVersionFrom8300_84147(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-52429: Interoperability -- <redacted-ip>_84147 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0369') + '_84147')

    def test_InteropUpgradeToSpecificVersionFrom8300_84147(self):
        self.systemVxoaUpgradeInteropCliTemp()
