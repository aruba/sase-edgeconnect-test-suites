import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81711_72012
]
class TestInteropUpgradeToSpecificVersionFrom81711_72012(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-45088: Interoperability -- <redacted-ip>_72012 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0341') + '_72012')

    def test_InteropUpgradeToSpecificVersionFrom81711_72012(self):
        self.systemVxoaUpgradeInteropCliTemp()
