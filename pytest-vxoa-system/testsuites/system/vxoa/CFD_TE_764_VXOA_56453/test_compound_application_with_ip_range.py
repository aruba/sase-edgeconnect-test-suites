import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_56453_cfd_temp import SystemVxoa56453CFDTemp

pytestmark = [
    pytest.mark.test_traceroute,
    pytest.mark.test_compound_application_with_ip_range
]
class TestCompoundApplicationWithIpRange(SystemVxoa56453CFDTemp, TestCase):
    """
    VXOA-61639: Compound application not matching correctly with IP range - VXOA-55933
    Features: CFD, ping, traceroute, VRF, Compound Application, SaaS
    author: Anil Rao
    """

    def init(self):
        self.udp_ports = [8000]
        self.application_id = 3
        self.application_name = "Anil_iperf"
        self.confidence = 100
        self.protocol_name = "tcp/udp"
        self.range_end = "30"
        self.ip_range = str(self.ecvb_lan0) + "-" + self.range_end
        self.ping_flag = 0
        self.application_name_under_flow = self.application_name + " (compound)"

    def test_compound_application_with_ip_range(self):
        self.add_segments()
        self.set_label()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.removeBIO()
        self.MPLS1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][0]])
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": self.MPLS1, "backup": []},
                     'boostTraffic': True,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": [], "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.Catchall, sps=[self.sp1, self.sp2])

        self.step.genStep("Create a application definition {}".format(self.application_name))
        application_data = {
            "id": self.application_id,
            "name": self.application_name,
            "confidence": self.confidence,
            "protocol": self.protocol_name,
            "either_ip": self.ip_range
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_POST % str(self.application_id), application_data)
        time.sleep(60)
        self.step.genInfo("application definition {} created successfully!".format(self.application_name))

        self.step.genStep("Check if ping to {} works".format(self.flow_dst_ip1))
        self.ping_flag = self.ping_status(self.src_sess1, self.flow_dst_ip1)
        assert self.ping_flag, 'ping not successful! ping_status:{}'.format(self.ping_flag)

        self.step.genStep("Send udp traffic and check traffic hits compound application definition {}".format(self.application_name))
        self.sendallTraffic(src=self.traffic_src, dst=self.traffic_dst, ping=False, tcp_ports=[], udp_ports=self.udp_ports)

        proto_map = {"udp": self.udp_ports[0]}
        for proto, port in list(proto_map.items()):
            expected_flow_details_sp1 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': proto
            },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Application',
             'value': self.application_name_under_flow
             }]
            expected_flow_details_sp2 = expected_flow_details_sp1

            assert_true(self.verifyFlowDetail(src_ip=self.flow_dst_ip, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=port,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
            assert_true(self.verifyFlowDetail(src_ip=self.flow_dst_ip, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=port,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp2))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % str(self.application_id))
            time.sleep(60)
            self.step.genInfo("application definition {} deleted successfully!".format(self.application_name))
            self.removeBIO()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)