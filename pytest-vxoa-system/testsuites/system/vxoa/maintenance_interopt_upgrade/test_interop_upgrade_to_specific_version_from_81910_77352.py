import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81910_77352
]
class TestInteropUpgradeToSpecificVersionFrom81910_77352(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-52432: Interoperability -- <redacted-ip>_77352 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0365') + '_77352')

    def test_InteropUpgradeToSpecificVersionFrom81910_77352(self):
        self.systemVxoaUpgradeInteropCliTemp()
