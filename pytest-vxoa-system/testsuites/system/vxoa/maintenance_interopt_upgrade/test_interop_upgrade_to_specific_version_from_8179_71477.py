import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom8179_71477
]
class TestInteropUpgradeToSpecificVersionFrom8179_71477(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-44534: Interoperability -- <redacted-ip>_71477 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0339') + '_71477')

    def test_InteropUpgradeToSpecificVersionFrom8179_71477(self):
        self.systemVxoaUpgradeInteropCliTemp()
