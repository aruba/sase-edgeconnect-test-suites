import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_overlapping_lan_subnet,
    pytest.mark.overlapping_lan_subnet,
    pytest.mark.test_overlapping_lan_subnet_admin_up_lan0
]
class TestOverlappingLanSubnetAdminUpLan0(SystemVxoaOverlappingLanSubnetTemp, TestCase):
    """
    VXOA-47374:Configure two routes to destination X using LAN0 & LAN1 interfaces with LAN0 lowest priority,
    bring up LAN0 again, verify traffic to X egress on  LAN0
    author: Roxanne
    """

    def init(self):
        pass

    def test_overlapping_lan_subnet_admin_up_lan0(self):
        self.configStaticRoute()
        self.configIpRoute()
        self.createTunnel()

        self.adminDownInterface(self.tb_para['SP6_APPIP'], down=True)
        time.sleep(10)
        self.adminDownInterface(self.tb_para['SP6_APPIP'], down=False)
        self.configIpRouteForLan0()
        time.sleep(10)
        self.verifyFlowByTcpDump('lan0', self.tb_para['SP6_APPIP'])

        self.sendIperfTraffic()
        self.verifyFlow('lan0')