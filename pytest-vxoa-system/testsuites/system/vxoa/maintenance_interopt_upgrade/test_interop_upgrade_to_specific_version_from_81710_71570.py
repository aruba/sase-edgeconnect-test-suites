import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81710_71570
]
class TestInteropUpgradeToSpecificVersionFrom81710_71570(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-44535: Interoperability -- <redacted-ip>_71570 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0340') + '_71570')

    def test_InteropUpgradeToSpecificVersionFrom81710_71570(self):
        self.systemVxoaUpgradeInteropCliTemp()
