import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf_rlog,
    pytest.mark.test_tc14_zbf_remote_logging_with_IPF_with_syslog
]
class TestZbfRemoteLoggingWithIPFWithSyslog(SystemVxoaZoneBasedFirewallRemoteLogTemp, TestCase):
    """
    VXOA-51415: Verify explicit policy for flow creation, logging and deletion for diff zones with IPF rule set and verify with traffic

    Allow/Deny traffic from lan to wan should be observed in syslog.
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

    def test_tc14_zbf_remote_logging_with_IPF_with_syslog(self):
        policy_map = {"data":
            {"map1":
                 {"0_3":
                      {"prio":
                           {"10": {"match": {"acl": self.acl_tcp_allow},
                                   "misc": {"rule": "enable", "logging": "enable", "logging_priority":"7"}, "comment": "", "gms_marked": False, "set": {"action": "allow"}},
                            "20": {"match": {"acl": self.acl_udp_icmp_allow},"misc": {"rule": "enable", "logging": "enable", "logging_priority":"7"}, "comment": "", "gms_marked": False, "set": {"action": "deny"}}}}}}, "options": {"merge": False, "templateApply": False}}

        destsubnet = self.src_ip + "/32"
        ipf_data = [{"srcSubnet": (lab_credentials.get('ip_0385') + "/32"), "destSubnet": destsubnet, "destPort": "", "protocol": "", "targetIp": "", "targetPort": "", "comment" : ""}]
        self.addSecurityPolicies(policy_map)
        self.intf_zone = {'wan0': self.zone_ids[2], 'wan1': self.zone_ids[3], 'lan0': self.zone_ids[0]}
        self.setInterfaceZone(self.intf_zone)
        wan_fw = {"wan0": "1"}
        self.setWanFirewall(wan_fw)
        self.setInboundPortForwarding(ipf_data=ipf_data)
        self.dst_ip=(lab_credentials.get('ip_0385'))
        self.systemVxoaZoneBasedFirewallRemoteLog(remote_log_sev='Info', deny_all_log_level=7, traffic_ports=['0'], checkpassthrough=True)
        self.delSecurityPolicy(smap='map1', from_zone_id=0, to_zone_id=3)
        self.dst_ip = self.tgs[1]['datapath_ip']
        self.setInboundPortForwarding(ipf_data=[])
        wan_fw = {"wan0": "0"}
        self.setWanFirewall(wan_fw)