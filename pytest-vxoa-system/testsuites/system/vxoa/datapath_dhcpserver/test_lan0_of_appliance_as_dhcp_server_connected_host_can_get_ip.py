import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router_sanity,
    pytest.mark.datapath_sanity_dhcp,
    pytest.mark.datapath_dhcpserver,
    pytest.mark.TestLan0OfApplianceAsDhcpServerConnectedHostCanGetIp
]
class TestLan0OfApplianceAsDhcpServerConnectedHostCanGetIp(SystemVxoaDhcpServerTemp, TestCase):
    """
    vxoa-3399:Configure lan0 of appliance as DHCP server and connected host can get ip address
    author: ytan
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 100

    def test_Lan0OfApplianceAsDhcpServerConnectedHostCanGetIp(self):
        self.systemVxoaDhcpServerTemp()


