import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpserver,
    pytest.mark.TestAddVlanTagToLan0AndCreateAVlanInterfaceOnEth1OfTg
]
class TestAddVlanTagToLan0AndCreateAVlanInterfaceOnEth1OfTg(SystemVxoaDhcpServerTemp, DhcpHelpers, TestCase):
    """
    vxoa-3403:Add vlan tag to lan0 and create a vlan interface on eth1 of tg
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
        self.lease = 60
        self.lanVlanId = 99
        self.reboot_required = True
        self.skip_errors = True

    def test_AddVlanTagToLan0AndCreateAVlanInterfaceOnEth1OfTg(self):
        self.systemVxoaDhcpServerTemp()
