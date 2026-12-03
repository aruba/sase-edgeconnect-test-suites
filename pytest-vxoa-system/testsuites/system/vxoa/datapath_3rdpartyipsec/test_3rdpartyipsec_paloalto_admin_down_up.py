import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.test_3rdpartyipsec_paloalto_admin_down_up,
    pytest.mark.skip()
]
class Test3rdPartyIpsecPaloaltoAdminDownUp(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-46598: Verify admin down|UP works with IPSec tunnel.

    Disabled Palo Alto testcases from 3rd party IPsec jobs till we get license renewed
     author: yizhang
    """
    def init(self):
        self.ike_preshared_key = self.preshared_key #<redacted>
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ike_encryption = self.ike_encryption_data[0] #aes128
        self.ike_dh = self.ike_dh_data[1] #14
        self.ike_lifetime = self.ike_lifetime_data[1] #60
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_identifier = self.public_ip[0] #<redacted-ip>
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_encryption = self.ipsec_encryption_data[3] #aes128
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0] #14
        self.ipsec_lifetime = self.ipsec_lifetime_data[1] #60
        self.ipsec_lifebytes = self.ipsec_lifebytes_data[1] #50

        self.remote_ip = self.drive_data['paloalto_remote_ip']

    def adminTunnel(self, tunnel, down=True):
        action = "down" if down else "up"
        self.step.genStep("Admin %s tunnel %s." % (action, tunnel))
        self.spsessions[0].execute("interface tunnel %s admin %s" % (tunnel, action))

    def test_3rdpartyipsec_paloalto_admin_down_up(self):
        self.pt_tunnel = self.drive_data['pt_tunnel'][:1]
        self.createPtTunnel()
        self.verifyTunnelUp()
        self.adminTunnel(self.pt_tunnel[0], down=True)
        self.step.genStep("Sleep 10 seconds.")
        time.sleep(10)
        assert_false(self.tun_cli.verifyTunnelUp(self.spsessions[0], self.pt_tunnel[0], loops=1, interval=1))
        self.adminTunnel(self.pt_tunnel[0], down=False)
        self.verifyTunnelUp()


