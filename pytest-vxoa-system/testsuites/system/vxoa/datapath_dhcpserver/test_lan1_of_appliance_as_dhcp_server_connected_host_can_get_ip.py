import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpserver,
    pytest.mark.TestLan1OfApplianceAsDhcpServerConnectedHostCanGetIp
]
class TestLan1OfApplianceAsDhcpServerConnectedHostCanGetIp(SystemVxoaDhcpServerTemp, TestCase):
    """
    vxoa-3401:Configure lan1 of appliance as DHCP server and connected host can get ip address
    author: ytan
    """
    def init(self):
        self.interfaceNO = 2
        self.interfaceName = "eth2"
        self.lanInterfaceNO = 1
        self.lanInterfaceName = "lan1"
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 100

    def test_Lan1OfApplianceAsDhcpServerConnectedHostCanGetIp(self):
        self.systemVxoaDhcpServerTemp()


