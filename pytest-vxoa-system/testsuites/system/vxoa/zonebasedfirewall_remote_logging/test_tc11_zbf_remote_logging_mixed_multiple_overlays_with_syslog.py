import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_rlog,
    pytest.mark.test_tc11_zbf_remote_logging_mixed_multiple_overlays_with_syslog
]
class TestZbfRemoteLoggingMixedMultipleOverlaysWithSyslog(SystemVxoaZoneBasedFirewallRemoteLogTemp, TestCase):
    """
     VXOA-51412: Verify explicit policy for flow creation, logging and deletion between different zones with multiple overlays and verify with traffic

     Allow/Deny traffic from lan to overlay zone should be observed in syslog.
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

    def test_tc11_zbf_remote_logging_mixed_multiple_overlays_with_syslog(self):
        self.tunnelUpCount = self.tunnelUpCount + 1
        policy_map1 = {"data":
            {"map1":
                 {"0_1":
                      {"prio":
                           {"10": {"match": {"acl": self.acl_tcp_allow},
                                   "misc": {"rule": "enable", "logging": "enable", "logging_priority":"7"}, "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                            "20": {"match": {"acl": self.acl_udp_icmp_allow},"misc": {"rule": "enable", "logging": "enable", "logging_priority":"7"}, "comment": "", "gms_marked": False, "set": {"action": "deny"}}}}}}, "options": {"merge": False, "templateApply": False}}

        policy_map2 = {"data":
            {"map1":
                 {"0_3":
                      {"prio":
                           {"10": {"match": {"acl": self.acl_tcp_allow},
                                   "misc": {"rule": "enable", "logging": "enable", "logging_priority":"7"}, "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                            "20": {"match": {"acl": self.acl_udp_icmp_allow},"misc": {"rule": "enable", "logging": "enable", "logging_priority":"7"}, "comment": "", "gms_marked": False, "set": {"action": "deny"}}}}}}, "options": {"merge": False, "templateApply": False}}
        self.apply_overlays = {self.overlays[0]: None, self.overlays[2]: None}
        self.addSecurityPolicies(policy_map1)
        intf_zone = {'wan0': self.zone_ids[3], 'wan1': self.zone_ids[1], 'lan0': self.zone_ids[0]}
        self.setInterfaceZone(intf_zone)
        self.addSecurityPolicies(policy_map2)
        self.systemVxoaZoneBasedFirewallRemoteLog(remote_log_sev='Info', deny_all_log_level=7)
        self.tunnelUpCount = self.tunnelUpCount - 1
        self.apply_overlays = {self.overlays[1]: None}
        self.delSecurityPolicy(smap='map1', from_zone_id=0, to_zone_id=3)

