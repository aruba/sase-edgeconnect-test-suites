import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_dns_proxy_opcode_temp import SystemVxoaVrfDNSProxyOpcodeTemp

pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy_opcode,
    pytest.mark.test_tc10_dns_proxy_vrf_opcode_0_type_cname
]
class TestTc10DnsProxyVrfOpcode0TypeCname(SystemVxoaVrfDNSProxyOpcodeTemp, TestCase):
    """
    VXOA-62184: Test case for checking dns proxy with Opcode 0 with nslookup -type=CNAME

    Description:
    1. Configure logging level to debug using command: logging local debug
    2. Clear the DNS cache on EC-A
    3. Start monitoring logs on EC-A using the command:- arao-ecva # show log continuous matching "DNS proxy"
    4. Initiate a nslookup -type=CNAME to a well known site e.g google or facebook from TG-A
    5. monitoring log in step 3 should show the following trace :- [tunneld.DEBUG]: DNS proxy : qr:0, opcode:0 - Std DNS query; continue processing
    6. There should be 2 separate dns flows i.e from TG-A to DNS Proxy interface and from DNS Proxy interface to Public DNS.
       There should be no direct flow from TG-A to Public DNS

    Features: VRF, DNS, DNS proxy, DNS proxy Opcode, loopback, SNAT, udp, Route policy, nslookup
    author: Anil Rao
    """

    def init(self):
        self.passthrough_tunnel = self.drive_data["passthrough_tunnel"][0]

    def test_tc10_dns_proxy_vrf_opcode_0_type_cname(self):
        self.configure_logging_level(sps=[self.sp1], log_level="debug")
        self.cleardnscache(sps=[self.sp1])
        self.step.genStep("Start monitoring logs on EC-A using the command:- show log continuous matching \"DNS proxy\"")
        self.monitor_dns_proxy_opcode(sp=self.sp1)
        self.start_capture_logs(sp=self.sp1, output="output.txt")
        self.step.genStep("Initiate a nslookup -type=CNAME to a well known site e.g google or facebook from TG-A")
        try:
            tgs = createSpecificTgInfos(self.traffic_src, 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.tga_eth1_ip = tgs[0]['datapath_ip']
            self.traffic_sess.execute("nslookup -type=CNAME mail.google.com", timeout=20)
            self.traffic_sess.close()
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        self.validate_captured_logs(output="output.txt", input="[tunneld.DEBUG]: DNS proxy : qr:0, opcode:0 - Std DNS query; continue processing")

        expected_tga_lo_flow_details_sp1 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Map Name',
             'value': 'map1'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': self.BIO1
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'udp'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'DNS Proxy Processed',
             'value': 'Yes'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Orig Dest IP',
             'value': self.drive_data['flow_dst_ip'][1]
             }]

        assert_true(self.verifyFlowDetail(src_ip=self.tga_eth1_ip, dst_ip=self.loopbackip0, sp=self.sp1, port=53,
                                multiple_details=True, expected_flow_details=expected_tga_lo_flow_details_sp1))

        expected_lo_dns_flow_details_sp1 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Map Name',
             'value': 'map1'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': self.BIO1
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.passthrough_tunnel
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': self.passthrough_tunnel
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'udp'
             },
            {'section': 'NAT',
             'sub_section': 'WAN SNAT',
             'flow_field': 'NAT IP',
             'value': self.drive_data['ecva_wan1_ip'][0]
             },
            {'section': 'NAT',
             'sub_section': 'WAN SNAT',
             'flow_field': 'Original IP',
             'value': self.loopbackip0
             }]

        assert_true(self.verifyFlowDetail(src_ip=self.loopbackip0, dst_ip=self.drive_data['flow_dst_ip'][1], sp=self.sp1, port=53,
                            multiple_details=True, expected_flow_details=expected_lo_dns_flow_details_sp1))
