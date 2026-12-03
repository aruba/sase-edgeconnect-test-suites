import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_rlog,
    pytest.mark.test_tc02_zbf_remote_logging_implicit_deny_with_syslog
]
class TestZbfRemoteLoggingImplicitDenyWithSyslog(SystemVxoaZoneBasedFirewallRemoteLogTemp, TestCase):
    """
    VXOA-51403: Verify changing implicit drop logging and verify with traffic

    Drop all traffic between zones with implicit "deny all" and logs should be observed in syslog.
    author: srath
    """
    def init(self):
        self.tgs_name = ['autofeat1-tgc', 'autofeat1-tga']
        self.apply_overlays = {self.overlays[1]: None} # Overlay Business
        self.intf_zone = {'wan0': self.zone_ids[2], 'wan1':self.zone_ids[1],'lan0':self.zone_ids[0]}
        self.ports += list(self.drive_data['ports_business'])
        self.port_protocol_map = {'0': 'icmp', self.ports[-1]: 'udp', self.ports[-2]: 'tcp', self.ports[-3]: 'tcp', '80': 'tcp', '443': 'tcp'}
        self.flow_count = 1
        self.flow_index = 0
        self.tunnelUpCount = 3
        self.acl_tcp_allow = "acl_tcp_allow"
        self.acl_udp_icmp_allow = "acl_udp_icmp_allow"
        self.acl_http_allow = "acl_http_allow"
        self.addAcl()

    def test_tc02_zbf_remote_logging_implicit_deny_with_syslog(self):
        self.intf_zone = {'wan0': self.zone_ids[2], 'wan1': self.zone_ids[1], 'lan0': self.zone_ids[0]}
        self.setInterfaceZone(self.intf_zone)
        self.systemVxoaZoneBasedFirewallRemoteLog(deny_all_log_level=7, remote_log_sev='Info')
