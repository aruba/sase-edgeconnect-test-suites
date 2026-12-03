import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8177_70649
]
class TestInteropUpgradeToSpecificVersionFrom8177_70649(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-44075: Interoperability -- <redacted-ip>_70649 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0337') + '_70649')

    def test_InteropUpgradeToSpecificVersionFrom8177_70649(self):
        self.systemVxoaUpgradeInteropCliTemp()
