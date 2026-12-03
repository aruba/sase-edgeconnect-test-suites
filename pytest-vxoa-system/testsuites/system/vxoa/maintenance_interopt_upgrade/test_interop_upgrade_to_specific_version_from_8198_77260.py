import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8198_77260
]
class TestInteropUpgradeToSpecificVersionFrom8198_77260(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-52428: Interoperability -- <redacted-ip>_77260 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0363') + '_77260')

    def test_InteropUpgradeToSpecificVersionFrom8198_77260(self):
        self.systemVxoaUpgradeInteropCliTemp()
