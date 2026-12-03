import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8175_70250
]
class TestInteropUpgradeToSpecificVersionFrom8175_70250(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-44073: Interoperability -- <redacted-ip>_70250 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0335') + '_70250')

    def test_InteropUpgradeToSpecificVersionFrom8175_70250(self):
        self.systemVxoaUpgradeInteropCliTemp()
