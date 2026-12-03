import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8173_69560
]
class TestInteropUpgradeToSpecificVersionFrom8173_69560(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-43364:Interoperability -- <redacted-ip>_69560 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0333') + '_69560')

    def test_InteropUpgradeToSpecificVersionFrom8173_69560(self):
        self.systemVxoaUpgradeInteropCliTemp()
