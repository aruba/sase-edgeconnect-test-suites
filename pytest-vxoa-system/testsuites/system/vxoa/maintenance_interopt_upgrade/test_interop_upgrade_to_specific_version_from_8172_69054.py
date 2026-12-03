import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8172_69054
]
class TestInteropUpgradeToSpecificVersionFrom8172_69054(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-41077:Interoperability -- <redacted-ip>_69054 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0332') + '_69054')

    def test_InteropUpgradeToSpecificVersionFrom8172_69054(self):
        self.systemVxoaUpgradeInteropCliTemp()
