import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8176_70449
]
class TestInteropUpgradeToSpecificVersionFrom8176_70449(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-44074: Interoperability -- <redacted-ip>_70449 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0336') + '_70449')

    def test_InteropUpgradeToSpecificVersionFrom8176_70449(self):
        self.systemVxoaUpgradeInteropCliTemp()
