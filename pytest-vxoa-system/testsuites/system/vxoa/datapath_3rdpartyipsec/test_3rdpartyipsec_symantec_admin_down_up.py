import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_admin_down_up
]
class Test3rdPartyIpsecSymantecAdminDownUp(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-42466: Verify admin down|UP works with IPSec tunnel.

    author: yizhang
    """
    def init(self):
        self.ipsec_pfs_enable = True
        self.remote_ip = self.drive_data['symantec_remote_ip']

    def adminTunnel(self, tunnel, down=True):
        action = "down" if down else "up"
        self.step.genStep("Admin %s tunnel %s." % (action, tunnel))
        self.spsessions[0].execute("interface tunnel %s admin %s" % (tunnel, action))

    def test_3rdpartyipsec_symantec_admin_down_up(self):
        self.pt_tunnel = self.drive_data['pt_tunnel'][:1]
        self.createPtTunnel()
        self.verifyTunnelUp()
        self.adminTunnel(self.pt_tunnel[0], down=True)
        self.step.genStep("Sleep 10 seconds.")
        time.sleep(10)
        assert_false(self.tun_cli.verifyTunnelUp(self.spsessions[0], self.pt_tunnel[0], loops=1, interval=1))
        self.adminTunnel(self.pt_tunnel[0], down=False)
        self.verifyTunnelUp()


