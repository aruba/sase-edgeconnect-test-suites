import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8192_73764
]
class TestInteropUpgradeToSpecificVersionFrom8192_73764(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-47684: Interoperability -- <redacted-ip>_73764 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0357') + '_73764')

    def test_InteropUpgradeToSpecificVersionFrom8192_73764(self):
        self.systemVxoaUpgradeInteropCliTemp()