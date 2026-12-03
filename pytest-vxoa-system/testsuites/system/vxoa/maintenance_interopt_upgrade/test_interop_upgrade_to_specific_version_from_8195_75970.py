import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8195_75970
]
class TestInteropUpgradeToSpecificVersionFrom8195_75970(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-52425: Interoperability -- <redacted-ip>_75970 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0360') + '_75970')

    def test_InteropUpgradeToSpecificVersionFrom8195_75970(self):
        self.systemVxoaUpgradeInteropCliTemp()
