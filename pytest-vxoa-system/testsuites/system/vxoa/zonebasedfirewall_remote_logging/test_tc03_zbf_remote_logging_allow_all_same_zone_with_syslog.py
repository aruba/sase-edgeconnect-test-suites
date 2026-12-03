import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_rlog,
    pytest.mark.test_tc03_zbf_remote_logging_allow_all_same_zone_with_syslog
]
class TestZbfRemoteLoggingAllowAllSameZoneWithSyslog(SystemVxoaZoneBasedFirewallRemoteLogTemp, TestCase):
    """
     VXOA-51404: Verify explicit policy for flow creation, logging and deletion for allow all in the same zone and verify with traffic

     Allow all traffic between  same zones and logs should be observed in syslog.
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

    def test_tc03_zbf_remote_logging_allow_all_same_zone_with_syslog(self):
        policy_map = {"data":
                          {"map1":
                               {"2_2":
                                    {"prio":
                                         {"10": {"match": {"acl": ""},
                                                 "misc": {"rule": "enable", "logging": "enable", "logging_priority": "7"}, "comment": "",
                                                 "gms_marked": False, "set": {"action": "allow"}}}},
                                }},
                      "options": {"merge": False, "templateApply": False}}
        self.addSecurityPolicies(policy_map)
        self.intf_zone = {'wan0': self.zone_ids[2], 'wan1': self.zone_ids[2], 'lan0': self.zone_ids[2]}
        self.setInterfaceZone(self.intf_zone)
        self.systemVxoaZoneBasedFirewallRemoteLog(remote_log_sev='Info')
        self.delSecurityPolicy(smap='map1', from_zone_id=2, to_zone_id=2)