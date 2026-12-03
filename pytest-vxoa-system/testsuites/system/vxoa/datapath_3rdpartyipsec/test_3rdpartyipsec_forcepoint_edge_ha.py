import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_forcepoint,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_forcepoint_edge_ha,
    pytest.mark.skip()
]
class Test3rdPartyIpsecForcepointEdgeHA(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-49743: Test Edge HA with Forcepoint IPSec tunnels.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[0]  # aes128
        self.ike_dh = self.ike_dh_data[0]  # 2
        self.ike_lifetime = self.ike_lifetime_data[0]  # 1440
        self.ike_dpd_delay = self.ike_dpd_delay_data[0]  # 300
        self.ike_dpd_retry = self.ike_dpd_retry_data[0]  # 5
        self.ike_identifier_type = self.ike_identifier_type_data[0]  # ufqdn
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[3]  # aes128
        self.ipsec_pfs_enable = False
        self.ipsec_replay = self.ipsec_replay_data[0]  # 1024
        self.ipsec_lifetime = self.ipsec_lifetime_data[0]  # 480

        self.remote_ip = self.drive_data['forcepoint_remote_ip']
        self.ecv1_ipsec_tunnels = ['forcepoint_region1', 'forcepoint_region2_ForHA']
        self.ecv3_ipsec_tunnels = ['forcepoint_region2', 'forcepoint_region1_ForHA']

    def createAllTunnels(self):
        self.pt_tunnel = self.ecv1_ipsec_tunnels
        self.local_ip = [self.tb_params['ecv1-wan0-ip'], (lab_credentials.get('ip_2857'))]
        self.ike_identifier = self.drive_data['forcepoint_ufqdn_id']
        self.ike_identifier_remote = ["vpn-proxy.websense.net", "vpn-proxy.websense.net"]
        self.createPtTunnel()
        self.verifyTunnelUp()

        self.pt_tunnel = self.ecv3_ipsec_tunnels
        self.local_ip = [self.tb_params['ecv3-wan0-ip'], (lab_credentials.get('ip_2854'))]
        self.ike_identifier = [self.drive_data['forcepoint_ufqdn_id'][1], self.drive_data['forcepoint_ufqdn_id'][0]]
        self.remote_ip = [self.drive_data['forcepoint_remote_ip'][1], self.drive_data['forcepoint_remote_ip'][0]]
        self.createPtTunnel(1)
        self.verifyTunnelUp(1)

    def test_3rdpartyipsec_forcepoint_edge_ha(self):
        self.systemVxoa3rdPartyIpsecEdgeHATemp()

    def restore(self):
        self.pt_tunnel = self.ecv1_ipsec_tunnels + self.ecv3_ipsec_tunnels
        self.changeVRRPPriority(priority=self.vrrp_priority_orig, role='backup', sp_index=1)
        self.restoreHADeployment()
