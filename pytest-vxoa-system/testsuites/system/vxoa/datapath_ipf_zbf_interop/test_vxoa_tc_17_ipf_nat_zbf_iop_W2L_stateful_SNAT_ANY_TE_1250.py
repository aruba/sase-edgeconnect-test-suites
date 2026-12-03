import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.ipf_zbf_interop_TE_1250,
    pytest.mark.test_vxoa_tc_17_ipf_nat_zbf_iop_W2L_stateful_SNAT_ANY_TE_1250
]
class testVxoaTc17IpfNatZbfIopW2LStatefulSNATAnyTe1250(SystemVxoaIpfZbfInterOp, FlowsHelpers, TestCase):
    """
    TE-1250:    IPF and ZBF Interop tests
    author:     Pavan

    Topology:
                SQA-AUTO4-wanem [client] eth2------------------------wan0 SQA-AUTO4-ECVB lan1------------------------eth1 SQA-AUTO4-tgb2 [Server]
                        Iperf client          ========================= passthrough tunnel =========================         Iperf Server

    Testcase:   Verify ZBF rules can be applied to IPF NATed traffic in Stateful + SNAT mode in W2L direction. Verify with ANY

    Test steps:
                1. On the Orchestrator create IPF rule matching Source subnet of Wan0 and destination as lan0 IP of TG with Translate option set with protocol as any
                2. Configuration> Overlay & Security > Security > Inbound Port Forwarding
                3. On the DUT Deployment page configure the lan and wan interfaces to be on Default Zone with Stateful+ SNAT Firewall mode
                4. On the Orchestrator add a Deny rule under ZBF for DUT matching wan0 subnet IP as source and lan0 subnet IP as destination and protocol as ANY
                5. Configuration> Overlay & Security > Security > Firewall Zone Security Policies
                6. Send a ping from SQA-AUTO4-wanem to SQA-AUTO4-tgb2 lan0 attached IP
                7. Verify that ping is able to go through
                8. Using iperf from SQA-AUTO4-wanem send a UDP pkt to SQA-AUTO4-tgb2 lan0 attached IP
                9. Verify that the TCP pkt is dropped
                10. Verify that security policy drops are incrementing in “tunbug l0” output
                11. Repeat the tests by changing the protocol in ZBF rule to UDP, ICMP and any

    Supported VXOA version: NA
    Feature:                IPF, ZBF
    Keyword:                IPF, ZBF
    Category/Group:         ipf_zbf_interop_TE_1250
    """
    def init(self):

        self.ping_pkt_len_exp = '64'
        self.ping_pkt_len_list = ['56']
        self.pkt_len_list = ['64']
        self.default_wan0_mtu = '1500'

        self.dst_ip = self.tb_params.get('TGB2-ETH1')
        self.dst = self.tb_params.get('TGB2-ETH1').split(".")[:3]
        self.dst.append("0")
        self.dst_subnet=(".").join(self.dst)
        self.src_ip = self.tb_params.get('WANEM-ETH2')
        self.src = self.tb_params.get('WANEM-ETH2').split(".")[:3]
        self.src.append("0")
        self.src_subnet=(".").join(self.src)
        self.port_configuration = [
            {
                "srcSubnet": self.src_subnet + "/24",
                "destSubnet": self.dst_subnet + "/24",
                "destPort": "0-65535",
                "protocol": "any",
                "targetIp": self.dst_ip,
                "targetPort": "0-65535",
                "comment": ""
            }
        ]
        self.port = 2015
        self.prot = "tcp"
        self.pt_tunnel = "test1_pt"
        self.pt_tunnel2 = "test2_pt"
        self.fCli = FlowsCli()

    def test_vxoa_tc_17_ipf_nat_zbf_iop_W2L_stateful_SNAT_ANY_TE_1250(self):

        self.update_deployment_profile(sp=self.sps[1], fwmode_update=True, interfaces=['wan0'],fwmodes=["StatefulSNAT"])

        self.step.genStep("Configure Inbound Port Forwarding on ECVB with src subnet: %s and dst subnet: %s"
                          % (self.src_subnet , self.dst_subnet))
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=self.port_configuration)

        self.step.genStep("DElete any vague security policies alread present in the appliance")
        self.deleteSecurityPolicyMap(self.sps[1], map_name="map1")

        self.step.genStep("Add security policies alread present in the appliance")
        self.addSecurityPolicy_GMS(self.sps[1], policy_data=None, prot="any", src_zone="Default", dst_zone="Default", action="allow",
                              acl="",priority='10', logging="disable", logging_priority="0", rule='enable', match_json=None)

        self.security_Policy_drop_count_bfr = self.verifySecurityPolicyDropCounter()
        self.ping_result = self.sendIcmpTraffic(self.wanem_session, self.dst_ip, ping_len="56", count='20')
        assert_true("100% packet loss" in self.ping_result)
        self.security_Policy_drop_count_after = self.verifySecurityPolicyDropCounter()
        self.step.genStep("Verify Security policy  drop is incrementing: drop2 >= drop1")
        assert_true(int(self.security_Policy_drop_count_after) >= int(self.security_Policy_drop_count_bfr))


        self.security_Policy_drop_count_bfr = self.verifySecurityPolicyDropCounter()
        self.sendTraffic(prot="udp")
        self.verifyNoFlows(ports=[self.port], ips=[self.src_ip, self.dst_ip],prot="udp", tunnel=self.pt_tunnel)
        self.security_Policy_drop_count_after = self.verifySecurityPolicyDropCounter()
        self.step.genStep("Verify Security policy  drop is incrementing: drop2 >= drop1")
        assert_true(int(self.security_Policy_drop_count_after) >= int(self.security_Policy_drop_count_bfr))

        self.security_Policy_drop_count_bfr = self.verifySecurityPolicyDropCounter()
        self.sendTraffic(prot="tcp")
        self.verifyNoFlows(ports=[self.port], ips=[self.src_ip, self.dst_ip], prot="tcp", tunnel=self.pt_tunnel)
        self.security_Policy_drop_count_after = self.verifySecurityPolicyDropCounter()
        self.step.genStep("Verify Security policy  drop is incrementing: drop2 >= drop1")
        assert_true(int(self.security_Policy_drop_count_after) >= int(self.security_Policy_drop_count_bfr))

    def tearDown(self):
        self.step.genStep("Testcase TearDown")
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=[])
        self.update_deployment_profile(sp=self.sps[1], fwmode_update=True, interfaces=['wan0'], fwmodes=["AllowAll"])
        self.wanem_session.execute("killall iperf")
        self.tgb_server.execute("killall iperf")
        self.deleteSecurityPolicyMap(self.sps[1], map_name="map1")
        #self.removeBIO()




