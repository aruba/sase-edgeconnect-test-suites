import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81512_71233,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81512_71233(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-44532: Interoperability -- <redacted-ip>_71233 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0322') + '_71233')

    def test_InteropUpgradeToSpecificVersionFrom81512_71233(self):
        self.systemVxoaUpgradeInteropCliTemp()
