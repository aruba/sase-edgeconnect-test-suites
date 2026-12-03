import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8181_71799,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom8181_71799(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-45087: Interoperability -- <redacted-ip>_71799 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0353') + '_71799')

    def test_InteropUpgradeToSpecificVersionFrom8181_71799(self):
        self.systemVxoaUpgradeInteropCliTemp()
