import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.interfaces,
    pytest.mark.test_interfaces_monitoruser,
    pytest.mark.monitoruser
]
class TestInterfacesMonitorUser(VxoaMonitorUserTemp,unittest.TestCase):
    """
    Verify monitor user can not do any operation in Configuration-Interfaces page
    author: rwei
    """
    def init(self):
        self.page = ConfInterfaces()
        mtu = str(random.choice(list(range(700, 9001))))
        self.table_data = {self.page.htb:{'row':self.drive_data['interfaces_name'][3], 'value':{self.page.el['table mtu']:mtu}}}
    
    def test_InterfacesMonitorUser(self):
        self.vxoaMonitorUserTemp()
