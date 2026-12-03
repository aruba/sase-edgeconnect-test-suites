import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_nat_d,
    pytest.mark.datapath_nat_d,
    pytest.mark.test_ipsec_udp_change_nat_ip_tunnel_rebuild_cross_connnect
]
class TestIPSecUDPChangeNatIPCrossConnectVerifyTunnelRebuild(SystemVxoaNatDTemp, TestCase):
    """
    VXOA-51792: Create an IPSEC UDP tunnel between two appliances sitting behind NAT devices. Add Cross connect.
    Verify that the tunnels are up and running.
    Change the NAT IP of one side on NAT device and verify that the tunnels are rebuilt.
    cross connect + case1
    author: Roxanne
    """
    def init(self):
        self.cross = True

    def test_ipsec_udp_change_nat_ip_tunnel_rebuild_cross_connnect(self):
        # steps:
        # enable nat flag: wan0 and wan1, use two link
        # appliance B wan0 nat1-> wan0 nat2
        # appliance B wan1 nat1-> wan1 nat2
        for i in range(self.loop):
            self.systemVxoaNatTDtemp()
            self.step.genInfo("Loop --- %s" % i)