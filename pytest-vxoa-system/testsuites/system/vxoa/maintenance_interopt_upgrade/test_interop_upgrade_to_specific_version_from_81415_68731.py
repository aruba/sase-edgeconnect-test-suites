import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81415_68731,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81415_68731(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-41074:Interoperability -- <redacted-ip>_68731 to specific version
    author: xkong
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0309') + '_68731')

    def test_InteropUpgradeToSpecificVersionFrom81415_68731(self):
        self.systemVxoaUpgradeInteropCliTemp()
