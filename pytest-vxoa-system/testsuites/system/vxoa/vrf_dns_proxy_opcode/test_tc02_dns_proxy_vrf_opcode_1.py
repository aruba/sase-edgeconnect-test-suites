import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_dns_proxy_opcode_temp import SystemVxoaVrfDNSProxyOpcodeTemp

pytestmark = [
    pytest.mark.systemtest_vrf_dns_proxy_opcode,
    pytest.mark.test_tc02_dns_proxy_vrf_opcode_1
]
class TestTc02DnsProxyVrfOpcode1(SystemVxoaVrfDNSProxyOpcodeTemp, TestCase):
    """
    VXOA-62176: Test case for checking dns proxy with Opcode 1

    Pre-requisite: Copy the iquery_gen file from https://jira.example.com/browse/VXOA-61609 to source tg (arao-tga)
                   in /root folder and change the permission to +x
    Description:
    1. Configure logging level to debug using command: logging local debug
    2. Clear the DNS cache on EC-A
    3. Start monitoring logs on EC-A using the command:- arao-ecva # show log continuous matching "DNS proxy"
    4. Execute iquery_gen from TG-A
    5. iquery_gen response should contain "message sent 12 bytes recvd"
    6. monitoring log in step 3 should show the following trace :- [tunneld.DEBUG]: DNS proxy : qr:0, opcode:1 - Non-std DNS query; do not process
    7. There should be single flows i.e from TG-A to Public DNS. NAT tab should show Original IP as <redacted-ip>

    Features: VRF, DNS, DNS proxy, DNS proxy Opcode, loopback, SNAT, udp, Route policy
    author: Anil Rao
    """

    def init(self):
        self.passthrough_tunnel = self.drive_data["passthrough_tunnel"][0]

    def test_tc02_dns_proxy_vrf_opcode_1(self):
        self.configure_logging_level(sps=[self.sp1], log_level="debug")
        self.cleardnscache(sps=[self.sp1])
        self.step.genStep("Start monitoring logs on EC-A using the command:- show log continuous matching \"DNS proxy\"")
        self.monitor_dns_proxy_opcode(sp=self.sp1)
        self.start_capture_logs(sp=self.sp1, output="output.txt")
        self.step.genStep("Execute iquery_gen from TG-A")
        try:
            tgs = createSpecificTgInfos(self.traffic_src, 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.tga_eth1_ip = tgs[0]['datapath_ip']
            self.iquery_response = self.traffic_sess.execute("./iquery_gen", timeout=10)
            self.traffic_sess.close()
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))

        assert_true("message sent\r\n12 bytes recvd" in self.iquery_response, "iquery message not sent")
        self.validate_captured_logs(output="output.txt", input="[tunneld.DEBUG]: DNS proxy : qr:0, opcode:1 - Non-std DNS query; do not process")

        expected_tga_dns_flow_details_sp1 = [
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
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Source IP',
             'value': self.tga_eth1_ip
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Dest IP',
             'value': self.drive_data['flow_dst_ip'][1]
             },
            {'section': 'NAT',
             'sub_section': 'WAN SNAT',
             'flow_field': 'NAT IP',
             'value': self.drive_data['ecva_wan1_ip'][0]
             },
            {'section': 'NAT',
             'sub_section': 'WAN SNAT',
             'flow_field': 'Original IP',
             'value': self.tga_eth1_ip
             }]

        assert_true(self.verifyFlowDetail(src_ip=self.tga_eth1_ip, dst_ip=self.drive_data['flow_dst_ip'][1], sp=self.sp1, port=53,
                            multiple_details=True, expected_flow_details=expected_tga_dns_flow_details_sp1))
