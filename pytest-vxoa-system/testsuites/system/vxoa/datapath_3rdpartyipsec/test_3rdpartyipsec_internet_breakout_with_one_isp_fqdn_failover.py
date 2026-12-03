import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_3rdpartyipsec,
    pytest.mark.datapath_3rdpartyipsec_mini,
    pytest.mark.test_3rdpartyipsec_internet_breakout_with_one_isp_fqdn_failover
]
class Test3rdPartyIpsecInternetBreakoutWithOneISPFQDNFailover(SystemVxoa3rdPartyIPSecTemp, TestCase):
    """
    VXOA-44931: Test Internet Breakout with one ISP using 3rd Party IPSec tunnels failover (FQDN VPN credential)
    
    author: yizhang
    """
    def init(self):
        self.ike_auth = self.ike_auth_data[0]  # sha1
        self.ike_encryption = self.ike_encryption_data[0]  # aes128
        self.ike_dh = self.ike_dh_data[0]  # 2
        self.ike_lifetime = self.ike_lifetime_data[0]  # 480
        self.ike_dpd_delay = self.ike_dpd_delay_data[0]  # 300
        self.ike_dpd_retry = self.ike_dpd_retry_data[0]  # 3
        self.ike_identifier_type = self.ike_identifier_type_data[0]  # ufqdn
        self.ike_identifier = [self.fqdn[0], self.fqdn[0]]  # <redacted-email>
        self.ike_mode = self.ike_mode_data[0]  # aggressive
        self.ipsec_auth = self.ipsec_auth_data[0]  # sha1
        self.ipsec_encryption = self.ipsec_encryption_data[0]  # null
        self.ipsec_replay = self.ipsec_replay_data[0]  # 1024
        self.ipsec_lifetime = self.ipsec_lifetime_data[0]  # 60
        self.ipsec_pfs = self.ipsec_pfs_data[0]  # 14

    def sendFlows(self):
        self.tg['tgsess'].execute(("nohup iperf -c " + lab_credentials.get('ip_0013') + " -p 5001 -u -t 1200000 &"))
        time.sleep(3)

    def test_3rdpartyipsec_internet_breakout_with_one_isp_fqdn_failover(self):
        if self.ike_version == '2':
            self.ike_identifier_remote = self.remote_ip
        else:
            self.ike_identifier_remote = ["", ""]
        self.systemVxoa3rdPartyIpsecFailoverTemp()
