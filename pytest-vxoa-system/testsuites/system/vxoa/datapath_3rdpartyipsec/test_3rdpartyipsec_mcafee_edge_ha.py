import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_mcafee,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_mcafee_edge_ha,
    pytest.mark.skip()
]
class Test3rdPartyIpsecMcafeeEdgeHA(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-49744: Test Edge HA with Mcafee IPSec tunnels.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[1]  # sha256
        self.ike_encryption = self.ike_encryption_data[0]  # aes128
        self.ike_dh = self.ike_dh_data[0]  # 2
        self.ike_lifetime = self.ike_lifetime_data[0]  # 1440
        self.ike_identifier_type = self.ike_identifier_type_data[1] #address
        self.ike_mode = self.ike_mode_data[1] #main
        self.ipsec_auth = self.ipsec_auth_data[1]  # sha256
        self.ipsec_encryption = self.ipsec_encryption_data[3]  # aes128
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[2]  # 2
        self.ipsec_replay = self.ipsec_replay_data[0]  # 1024
        self.ipsec_lifetime = self.ipsec_lifetime_data[0]  # 480

        self.remote_ip = self.drive_data['mcafee_remote_ip']
        self.ecv1_ipsec_tunnels = ['mcafee_region1', 'mcafee_region2_ForHA']
        self.ecv3_ipsec_tunnels = ['mcafee_region2', 'mcafee_region1_ForHA']

    def createAllTunnels(self):
        self.pt_tunnel = self.ecv1_ipsec_tunnels
        self.local_ip = [self.tb_params['ecv1-wan0-ip'], (lab_credentials.get('ip_2857'))]
        self.ike_identifier = [self.public_ip[0], self.public_ip[2]] #<redacted-ip>, <redacted-ip>
        self.createPtTunnel()
        self.verifyTunnelUp()

        self.pt_tunnel = self.ecv3_ipsec_tunnels
        self.local_ip = [self.tb_params['ecv3-wan0-ip'], (lab_credentials.get('ip_2854'))]
        self.ike_identifier = [self.public_ip[2], self.public_ip[0]] #<redacted-ip>, <redacted-ip>
        self.remote_ip = [self.drive_data['mcafee_remote_ip'][1], self.drive_data['mcafee_remote_ip'][0]]
        self.ike_identifier_remote = self.remote_ip
        self.createPtTunnel(1)
        self.verifyTunnelUp(1)

    def test_3rdpartyipsec_mcafee_edge_ha(self):
        self.systemVxoa3rdPartyIpsecEdgeHATemp()

    def restore(self):
        self.pt_tunnel = self.ecv1_ipsec_tunnels + self.ecv3_ipsec_tunnels
        self.changeVRRPPriority(priority=self.vrrp_priority_orig, role='backup', sp_index=1)
        self.restoreHADeployment()
