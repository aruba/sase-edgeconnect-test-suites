import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_zscaler,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_zscaler_edge_ha,
    pytest.mark.skip()
]
class Test3rdPartyIpsecZscalerEdgeHA(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-49747: Test Edge HA with Zscaler IPSec tunnels.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[0]  # aes128
        self.ike_identifier_type = self.ike_identifier_type_data[0]  # ufqdn
        self.ike_mode = self.ike_mode_data[0] #aggressive
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null

        self.remote_ip = self.drive_data['zen']
        self.ecv1_ipsec_tunnels = ['zscaler_region1', 'zscaler_region2_ForHA']
        self.ecv3_ipsec_tunnels = ['zscaler_region2', 'zscaler_region1_ForHA']

    def createAllTunnels(self):
        self.pt_tunnel = self.ecv1_ipsec_tunnels
        self.local_ip = [self.tb_params['ecv1-wan0-ip'], (lab_credentials.get('ip_2857'))]
        self.ike_identifier = [self.drive_data['fqdn'][0], self.drive_data['fqdn'][2]]  # <redacted-email>, <redacted-email>
        self.createPtTunnel()
        self.verifyTunnelUp()

        self.pt_tunnel = self.ecv3_ipsec_tunnels
        self.local_ip = [self.tb_params['ecv3-wan0-ip'], (lab_credentials.get('ip_2854'))]
        self.ike_identifier = [self.drive_data['fqdn'][2], self.drive_data['fqdn'][0]]  # <redacted-email>, <redacted-email>
        self.remote_ip = [self.drive_data['zen'][1], self.drive_data['zen'][0]]
        self.ike_identifier_remote = self.remote_ip
        self.createPtTunnel(1)
        self.verifyTunnelUp(1)

    def test_3rdpartyipsec_zscaler_edge_ha(self):
        self.systemVxoa3rdPartyIpsecEdgeHATemp()

    def restore(self):
        self.pt_tunnel = self.ecv1_ipsec_tunnels + self.ecv3_ipsec_tunnels
        self.changeVRRPPriority(priority=self.vrrp_priority_orig, role='backup', sp_index=1)
        self.restoreHADeployment()
