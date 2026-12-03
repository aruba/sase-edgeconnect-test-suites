import pytest
import time
import clearpass_helper

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc56_mac_auth_source_local_branch_nat_invalid
]
class TestTC56NACMacAuthSourceLocalBranchNatInvalid(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-xxxxx:
        author: rbaranwal
        Test Steps:

        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc56_mac_auth_source_local_branch_nat_invalid(self):
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": ''.join(self.mac_addresses[0].split(':')),
            "value": ''.join(self.invalid_mac_addresses[0].split(':'))
        }
        self.cppm = clearpass_helper.Clearpass(self.clearpass_host, self.clearpass_client_id,
                                               self.clearpass_client_secret, self.clearpass_username,
                                               self.clearpass_password)
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        self.step.genStep("Configure Local Source Branch NAT on appliance")
        branch_nat_rule_data = {
            "map1":{
                "prio":{
                    "20":{
                        "dir":"inbound","enable":True,"comment":"","gms_marked":False,
                        "match":{
                            "intf":"any","proto":self.branch_nat_proto,
                            "src_subnet":self.branch_nat_src_subnets[0] + "/32",
                            "dst_subnet":self.branch_nat_dst_subnets[0] + "/32",
                            "dst_port":self.branch_nat_dst_port[0]},
                        "set":{
                            "trans_src":self.branch_nat_src_subnets[1] + "/32",
                            "trans_dst":self.branch_nat_dst_subnets[1] + "/32",
                            "trans_dport":self.branch_nat_dst_port[1]
                        }
                    }
                }
            }
        }
        appliancePostBySp(RestURL.NAT_SET_MAPS, branch_nat_rule_data, self.sp1)
        self.step.genStep("Add static mac entry for translated source on TG")
        self.tg_client1['tgsess'].execute("arp -i eth1 -s %s %s" % (self.branch_nat_src_subnets[1],
                                                                    self.source_local_lan_interface[1]))
        self.step.genStep("Start iperf server on TG and send traffic from appliance to TG")
        self.step.genStep("Configure mac auth on appliance")
        self.configure_mac_auth(self.sp1)
        self.step.genStep("Start iperf server on TG")
        self.tg_client1['tgsess'].execute("nohup iperf -s -p %s &" % self.branch_nat_dst_port[1])
        time.sleep(10)
        self.step.genStep("Send iperf traffic from appliance")
        spsess = self.spsession[self.sp1['name']]
        applianceCliToShell(spsess)
        spsess.execute("nohup iperf -c %s -p %s -t 120 -f 0.1M &" %
                       (self.branch_nat_dst_subnets[0], self.branch_nat_dst_port[0]))
        applianceShellToCli(spsess)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="HELD",
                                      eap_state="FAILURE2 (UNAUTHORIZED)",
                                      auth_type="MAC")
        # Restart iperf client after mac auth is successful, as per the accepted behavior in VXOA-75629
        applianceCliToShell(spsess)
        spsess.execute("killall -9 iperf")
        applianceShellToCli(spsess)
        self.resetFlows()
        time.sleep(60)
        applianceCliToShell(spsess)
        spsess.execute("nohup iperf -c %s -p %s -t 120 -f 0.1M &" %
                       (self.branch_nat_dst_subnets[0], self.branch_nat_dst_port[0]))
        applianceShellToCli(spsess)
        time.sleep(30)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Policy Drop'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Reason',
             'value': 'Dropped - MAC Not authenticated'
            },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT IP',
             'value': self.branch_nat_src_subnets[1]
             },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'Original IP',
             'value': self.branch_nat_src_subnets[0]
             },
            {'section': 'NAT',
             'sub_section': 'LAN DNAT',
             'flow_field': 'NAT IP',
             'value': self.branch_nat_dst_subnets[0]
             },
            {'section': 'NAT',
             'sub_section': 'LAN DNAT',
             'flow_field': 'Original IP',
             'value': self.branch_nat_dst_subnets[1]
             },
            {'section': 'NAT',
             'sub_section': 'LAN DNAT',
             'flow_field': 'NAT Port',
             'value': self.branch_nat_dst_port[0]
             },
            {'section': 'NAT',
             'sub_section': 'LAN DNAT',
             'flow_field': 'Original Port',
             'value': self.branch_nat_dst_port[1]
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.branch_nat_src_subnets[0], dst_ip=self.branch_nat_dst_subnets[0],
                                          sp=self.sp1, port=self.branch_nat_dst_port[0], multiple_details=True,
                                          expected_flow_details=expected_flow_details))

    def tearDown(self):
        self.step.genStep("Kill iperf server on TG")
        self.tg_client1['tgsess'].execute("killall -9 iperf")
        self.step.genStep("Kill iperf traffic on appliance")
        spsess = self.spsession[self.sp1['name']]
        applianceCliToShell(spsess)
        spsess.execute("killall -9 iperf")
        applianceShellToCli(spsess)
        branch_nat_rule_data = {"map1":{"prio":{}}}
        appliancePostBySp(RestURL.NAT_SET_MAPS, branch_nat_rule_data, self.sp1)
        self.tg_client1['tgsess'].execute("arp -d %s" % self.branch_nat_src_subnets[1])
        self.remove_nac_config(self.sp1)
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": ''.join(self.invalid_mac_addresses[0].split(':')),
            "value": ''.join(self.mac_addresses[0].split(':'))
        }
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])


