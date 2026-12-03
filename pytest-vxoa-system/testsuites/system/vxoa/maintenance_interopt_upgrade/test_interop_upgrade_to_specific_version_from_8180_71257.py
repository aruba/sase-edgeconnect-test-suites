import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8180_71257,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8180_71257(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-44536: Interoperability -- <redacted-ip>_71257 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0352') + '_71257')

    def test_InteropUpgradeToSpecificVersionFrom8180_71257(self):
        self.systemVxoaUpgradeInteropCliTemp()
