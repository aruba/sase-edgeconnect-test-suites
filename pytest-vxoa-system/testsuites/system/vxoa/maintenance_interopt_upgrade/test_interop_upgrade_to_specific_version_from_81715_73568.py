import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81715_73568
]
class TestInteropUpgradeToSpecificVersionFrom81715_73568(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-46980: Interoperability -- <redacted-ip>_73568 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0345') + '_73568')

    def test_InteropUpgradeToSpecificVersionFrom81715_73568(self):
        self.systemVxoaUpgradeInteropCliTemp()
