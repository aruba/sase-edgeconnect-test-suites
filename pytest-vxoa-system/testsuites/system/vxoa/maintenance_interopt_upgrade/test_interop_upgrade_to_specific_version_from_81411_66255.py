import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81411_66255,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom81411_66255(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-30748:Interoperability -- <redacted-ip>_66255 to specific version
    author: jli
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0305') + '_66255')
    
    def test_InteropUpgradeToSpecificVersionFrom81411_66255(self):
        self.systemVxoaUpgradeInteropCliTemp()
