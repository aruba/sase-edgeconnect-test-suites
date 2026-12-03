import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8190_72466
]
class TestInteropUpgradeToSpecificVersionFrom8190_72466(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-46285: Interoperability -- <redacted-ip>_72466 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0355') + '_72466')

    def test_InteropUpgradeToSpecificVersionFrom8190_72466(self):
        self.systemVxoaUpgradeInteropCliTemp()
