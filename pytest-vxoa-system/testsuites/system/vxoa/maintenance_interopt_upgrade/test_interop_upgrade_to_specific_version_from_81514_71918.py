import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81514_71918,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81514_71918(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-45089: Interoperability -- <redacted-ip>_71918 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0324') + '_71918')

    def test_InteropUpgradeToSpecificVersionFrom81514_71918(self):
        self.systemVxoaUpgradeInteropCliTemp()
