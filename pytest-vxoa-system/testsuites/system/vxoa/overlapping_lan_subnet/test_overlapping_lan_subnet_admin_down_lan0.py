import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_overlapping_lan_subnet,
    pytest.mark.overlapping_lan_subnet,
    pytest.mark.test_overlapping_lan_subnet_admin_down_lan0
]
class TestOverlappingLanSubnetAdminDownLan0(SystemVxoaOverlappingLanSubnetTemp, TestCase):
    """
    VXOA-47371:Configure two routes to destination X using LAN0 & LAN1 interfaces with LAN0 lowest priority,
    bring down LAN0, verify traffic to X egress on  LAN1
    author: Roxanne
    """
    def init(self):
        pass

    def test_overlapping_lan_subnet_admin_down_lan0(self):
        self.configStaticRoute()
        self.configIpRoute()
        self.createTunnel()

        self.adminDownInterface(self.tb_para['SP6_APPIP'], down=True)
        time.sleep(30)
        self.verifyFlowByTcpDump('lan1', self.tb_para['SP7_APPIP'])

        self.sendIperfTraffic()
        self.verifyFlow('lan1')

    def after(self):
        self.adminDownInterface(self.tb_para['SP6_APPIP'], down=False)

