import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_upgrade,
    pytest.mark.maintenance_interopt_upgrade,
    pytest.mark.TestInteropUpgradeToSpecificVersionFrom7310_56670,
    pytest.mark.skip()
]
class TestInteropUpgradeToSpecificVersionFrom7310_56670(SystemVxoaUpgradeInteropCliTemp, TestCase):
    """
    vxoa-3111:Interoperability -- <redacted-ip>_56670 to specific version
    author: yizhang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0249') + '_56670')
        self.image_url = "http://" + self.img_srv + "/builds/latest/%s/image-%s.zip"
    
    def test_InteropUpgradeToSpecificVersionFrom7310_56670(self):
        self.systemVxoaUpgradeInteropCliTemp()
