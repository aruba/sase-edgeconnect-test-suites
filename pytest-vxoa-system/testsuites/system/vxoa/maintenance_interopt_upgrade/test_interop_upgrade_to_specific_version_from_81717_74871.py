import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom81717_74871
]
class TestInteropUpgradeToSpecificVersionFrom81717_74871(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    VXOA-48983: Interoperability -- <redacted-ip>_74871 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0347') + '_74871')

    def test_InteropUpgradeToSpecificVersionFrom81717_74871(self):
        self.systemVxoaUpgradeInteropCliTemp()
