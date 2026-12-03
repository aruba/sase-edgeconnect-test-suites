import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.test_3rdpartyipsec_mcafee_different_src_ip_different_pops_failover
]
class Test3rdPartyIpsecMcafeeDifferentSrcIpDifferentPopsFailover(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-48145: Create multiple IPSec tunnels to McAfee POPs using different source IP to same destination IP; ensure tunnel comes up and browsing works over the tunnel.

    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[1]  # sha256
        self.ike_encryption = self.ike_encryption_data[0]  # aes128
        self.ike_dh = self.ike_dh_data[0]  # 2
        self.ike_lifetime = self.ike_lifetime_data[0]  # 1440
        self.ike_dpd_delay = self.ike_dpd_delay_data[0]  # 300
        self.ike_dpd_retry = self.ike_dpd_retry_data[0]  # 5
        self.ike_identifier_type = self.ike_identifier_type_data[1]  # address
        self.ike_identifier = self.drive_data['public_ip']
        self.ike_mode = self.ike_mode_data[1]  # main
        self.ipsec_auth = self.ipsec_auth_data[1]  # sha256
        self.ipsec_encryption = self.ipsec_encryption_data[3]  # aes128
        self.ipsec_pfs_enable = True
        self.ipsec_pfs = self.ipsec_pfs_data[2]  # 2
        self.ipsec_replay = self.ipsec_replay_data[0]  # 1024
        self.ipsec_lifetime = self.ipsec_lifetime_data[0]  # 480

        self.local_ip = [self.tb_params['ecv1-wan0-ip'], self.tb_params['ecv1-wan0-sub-ip']]
        self.remote_ip = self.drive_data['mcafee_remote_ip']

    #def before(self):
    #    self.route_lan_routing = 'lan0'
    #    self.port = "80"

    def sendFlows(self):
        self.tg['tgsess'].execute(("nohup iperf -c " + lab_credentials.get('ip_0013') + " -p 5001 -u -t 1200000 &"))
        time.sleep(3)

    def test_3rdpartyipsec_mcafee_different_src_ip_different_pops_failover(self):
        self.systemVxoa3rdPartyIpsecFailoverTemp()
