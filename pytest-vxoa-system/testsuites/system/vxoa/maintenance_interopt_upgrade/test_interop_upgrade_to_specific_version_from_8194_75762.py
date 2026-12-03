import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8194_75762
]
class TestInteropUpgradeToSpecificVersionFrom8194_75762(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-48984: Interoperability -- <redacted-ip>_75762 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0359') + '_75762')

    def test_InteropUpgradeToSpecificVersionFrom8194_75762(self):
        self.systemVxoaUpgradeInteropCliTemp()
