import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

#IKE_VERSION = os.environ['IKE_VERSION'] if "IKE_VERSION" in os.environ else '1'
#if IKE_VERSION == "1":
#    IKE_Check = False
#else:
#    IKE_Check = True
pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_netskope,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_netskope_edge_ha,
    pytest.mark.skip()
]
class Test3rdPartyIpsecNetskopeEdgeHA(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-53521: Test Edge HA with Netskope IPSec tunnels.
	Disabled Netskope testcases for IKEv1 (Netskope recently stopped support for IKEv1).
    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[0]  # aes128
        self.ike_dh = self.ike_dh_data[1]  # 14
        self.ike_lifetime = self.ike_lifetime_data[3]  # 480
        self.ike_dpd_delay = self.ike_dpd_delay_data[3]  # 10
        self.ike_dpd_retry = self.ike_dpd_retry_data[2]  # 3
        self.ike_identifier_type = self.ike_identifier_type_data[2]  # fqdn
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[1]  # aes256
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[0]  # 14
        self.ipsec_lifetime = self.ipsec_lifetime_data[4]  # 120

        self.remote_ip = self.drive_data['netskope_remote_ip']
        self.ecv1_ipsec_tunnels = ['netskope_region1', 'netskope_region2_ForHA']
        self.ecv3_ipsec_tunnels = ['netskope_region2', 'netskope_region1_ForHA']

    def createAllTunnels(self):
        self.pt_tunnel = self.ecv1_ipsec_tunnels
        self.local_ip = [self.tb_params['ecv1-wan0-ip'], (lab_credentials.get('ip_2857'))]
        self.ike_identifier = [self.drive_data['netskope_source_identity'][1], self.drive_data['netskope_source_identity'][3]]
        self.ike_identifier_local = self.ike_identifier
        self.ike_identifier_remote = [self.drive_data['netskope_remote_ip'][0], self.drive_data['netskope_remote_ip'][1]]
        self.remote_ip = [self.drive_data['netskope_remote_ip'][0], self.drive_data['netskope_remote_ip'][1]]
        self.createPtTunnel()
        self.verifyTunnelUp()

        self.pt_tunnel = self.ecv3_ipsec_tunnels
        self.local_ip = [self.tb_params['ecv3-wan0-ip'], (lab_credentials.get('ip_2854'))]
        self.ike_identifier = [self.drive_data['netskope_source_identity'][3], self.drive_data['netskope_source_identity'][1]]
        self.ike_identifier_local = self.ike_identifier
        self.ike_identifier_remote = [self.drive_data['netskope_remote_ip'][1], self.drive_data['netskope_remote_ip'][0]]
        self.remote_ip = [self.drive_data['netskope_remote_ip'][1], self.drive_data['netskope_remote_ip'][0]]
        self.createPtTunnel(1)
        self.verifyTunnelUp(1)

    def test_3rdpartyipsec_netskope_edge_ha(self):
        self.systemVxoa3rdPartyIpsecEdgeHATemp()

    def restore(self):
        self.pt_tunnel = self.ecv1_ipsec_tunnels + self.ecv3_ipsec_tunnels
        self.changeVRRPPriority(priority=self.vrrp_priority_orig, role='backup', sp_index=1)
        self.restoreHADeployment()
