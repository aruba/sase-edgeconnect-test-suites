import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81511_70836,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81511_70836(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-44257: Interoperability -- <redacted-ip>_70836 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0321') + '_70836')

    def test_InteropUpgradeToSpecificVersionFrom81511_70836(self):
        self.systemVxoaUpgradeInteropCliTemp()
