import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.systemtest_vxoa_3rdpartyipsec_symantec,
    pytest.mark.datapath_3rdpartyipsec_common,
    pytest.mark.test_3rdpartyipsec_symantec_edge_ha,
    pytest.mark.skip()
]
class Test3rdPartyIpsecSymantecEdgeHA(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-49746: Test Edge HA with Symantec IPSec tunnels.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0] #sha1
        self.ipsec_auth = self.ipsec_auth_data[0] #sha1
        self.ipsec_pfs_enable = True

        self.remote_ip = self.drive_data['symantec_remote_ip']
        self.ecv1_ipsec_tunnels = ['symantec_region1', 'symantec_region2_ForHA']
        self.ecv3_ipsec_tunnels = ['symantec_region2', 'symantec_region1_ForHA']

    def createAllTunnels(self):
        self.pt_tunnel = self.ecv1_ipsec_tunnels
        self.local_ip = [self.tb_params['ecv1-wan0-ip'], (lab_credentials.get('ip_2857'))]
        self.ike_identifier = [self.public_ip[0], self.public_ip[2]] #<redacted-ip>, <redacted-ip>
        self.createPtTunnel()
        self.verifyTunnelUp()

        self.pt_tunnel = self.ecv3_ipsec_tunnels
        self.local_ip = [self.tb_params['ecv3-wan0-ip'], (lab_credentials.get('ip_2854'))]
        self.ike_identifier = [self.public_ip[2], self.public_ip[0]] #<redacted-ip>, <redacted-ip>
        self.remote_ip = [self.drive_data['symantec_remote_ip'][1], self.drive_data['symantec_remote_ip'][0]]
        self.ike_identifier_remote = self.remote_ip
        self.createPtTunnel(1)
        self.verifyTunnelUp(1)

    def test_3rdpartyipsec_symantec_edge_ha(self):
        self.systemVxoa3rdPartyIpsecEdgeHATemp()

    def restore(self):
        self.pt_tunnel = self.ecv1_ipsec_tunnels + self.ecv3_ipsec_tunnels
        self.changeVRRPPriority(priority=self.vrrp_priority_orig, role='backup', sp_index=1)
        self.restoreHADeployment()
