import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8302_84188
]
class TestInteropUpgradeToSpecificVersionFrom8302_84188(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-52662: Interoperability -- <redacted-ip>_84188 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0371') + '_84188')

    def test_InteropUpgradeToSpecificVersionFrom8302_84188(self):
        self.systemVxoaUpgradeInteropCliTemp()
