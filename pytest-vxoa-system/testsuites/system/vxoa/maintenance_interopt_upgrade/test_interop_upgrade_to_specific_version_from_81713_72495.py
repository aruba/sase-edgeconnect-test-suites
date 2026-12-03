import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81713_72495
]
class TestInteropUpgradeToSpecificVersionFrom81713_72495(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-46282: Interoperability -- <redacted-ip>_72495 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0343') + '_72495')

    def test_InteropUpgradeToSpecificVersionFrom81713_72495(self):
        self.systemVxoaUpgradeInteropCliTemp()
