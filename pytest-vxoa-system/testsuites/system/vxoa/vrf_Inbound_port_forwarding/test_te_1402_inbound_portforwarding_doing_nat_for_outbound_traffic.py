import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vrf_IPF,
    pytest.mark.test_te_1402_inbound_portforwarding_doing_nat_for_outbound_traffic
]
class TestPortForwardingNATingOutboundTraffic(SystemVrfIPF, TestCase):
    """
    VXOA-77456: Inbound port forwarding doing NAT for outbound traffic
    TE-1402 IPF rule gets applied for L2W traffic when it is destined to the WAN port IP for which IPF is configured
    author: <redacted>
    Description: We have the inbound port forwarding rules for ECVA wan0 to be translated to IP 10.37.38.20. They also have traffic originating from the LAN side at this site going out to the same translated IP.
    We can see that instead of sending it directly to the destination IP its matching the Inbound port forwarding rule and doing a NAT for this destination which is causing the traffic to break.
    """
    def init(self):
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.dep_fwmodes[1]
        self.system_mod = 'inline'
        self.target_ip = (lab_credentials.get('ip_2102'))
        self.target_port = "9000-10999"
        self.port=["9780","9000"]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.src_tg=self.tgs[0]['tgsess']
        self.wanem_ip = self.tb_params['SP1_APPIP']
        self.tg_ip = self.tb_params['autovrf-tga2-eth1']
        self.src_segment = "Default (0)"
        self.dst_segment = "Default (0)"
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.src_ip = (lab_credentials.get('ip_3097'))
        self.tg_interface = "eth1"
        self.all_src_sess = [self.src_tg]
        self.interfaces = self.apply_vrf_interfaces
        self.vrfs = ["Default", "Default"]
        self.zones = ["Default", "Default"]
        self.fwmodes = ['AllowAll', 'StatefulSNAT']

    def before(self):
        # self.tg_ip is set after config TG

        self.port_configuration = [
            {
                "srcSubnet": self.ipf_src,
                "destSubnet": self.ipf_dst,
                "destPort": self.target_port,
                "protocol": "udp",
                "targetIp": self.target_ip,
                "targetPort": self.target_port,
                "gms_marked": False,
                "comment": "IPF rule for wan ip",
                "srcIf": "",
                "vrf_id": 0
            }
        ]

    def get_mac(self,spsession,intf):
        self.step.genStep("Get the MAC address of the sp interface %s"%intf)
        response=spsession.execute("sh int %s brief"%intf)
        # Regex pattern to extract MAC addresses
        pattern = r"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b"
        # Find all MAC addresses
        matches = re.findall(pattern, response)[0]
        return matches

    def send_traffic(self,dmac,src,dst,intf):
        self.step.genStep("Send traffic for the destined IPF rule from Tg using scapy")
        self.step.genInfo(f"executing this on tg {self.src_tg.session['name']} python3.8 /root/send_packet.py --dmac {dmac} --src {src} --dst {dst} --iface {intf}")
        self.src_tg.execute(f"python3.8 /root/send_packet.py --dmac {dmac} --src {src} --dst {dst} --iface {intf}")

    def test_te_1402_inbound_portforwarding_doing_nat_for_outbound_traffic(self):
        self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones,
                                           fwmodes=self.fwmodes)
        ipf_dst_ip = self.ipf_dst[1].split("/")[0]
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': self.src_segment
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': self.dst_segment
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Dest IP',
             'value': self.wanem_ip
             }
        ]
        expected_flow_details_failed_condition = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': self.src_segment
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': self.dst_segment
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Dest IP',
             'value': self.target_ip
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'NAT IP',
             'value': ipf_dst_ip
             },
            {'section': 'NAT',
             'sub_section': 'WAN DNAT',
             'flow_field': 'Original IP',
             'value': self.target_ip
             }
        ]
        self.step.genStep("Add Inbound Port Forwarding rule for the traffic ingressing to wan port")
        self.add_ipf_rule(dst_subnet=self.ipf_dst[1], dst_port=self.target_port, protocol="udp",
                          target_ip=self.target_ip, target_port=self.target_port, vrf=self.dst_segment)
        self.lmac= self.get_mac(spsession=self.spsessions[0], intf="lan2")
        self.step.genStep("Send traffic from LAN to WAN destined to wan interface of appliance")
        self.send_traffic(dmac=self.lmac,src=self.src_ip,dst=ipf_dst_ip, intf=self.tg_interface)
        pass_flag = 0
        try:
            response=self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.wanem_ip, sp=self.sp1, port=self.port[0], multiple_details=True, expected_flow_details=expected_flow_details)
            assert_true(response)
            pass_flag = 1
        except:
            response=self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.target_ip, sp=self.sp1, port=self.port[0], multiple_details=True, expected_flow_details=expected_flow_details_failed_condition)
            assert_true(response)
            self.step.genInfo("Exception VXOA-77456: The flow is Nat'd for LAN to WAN traffic, IPF rule is applied for L2W traffic when it destined to WAN intf")
            pass_flag = 0
        finally:
            assert_true(pass_flag,"Flow is not as expected")

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic(only_source=True)
            self.resetFlows()
            self.del_ipf_rule()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)