import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81716_74070
]
class TestInteropUpgradeToSpecificVersionFrom81716_74070(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-47683: Interoperability -- <redacted-ip>_74070 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0346') + '_74070')

    def test_InteropUpgradeToSpecificVersionFrom81716_74070(self):
        self.systemVxoaUpgradeInteropCliTemp()
