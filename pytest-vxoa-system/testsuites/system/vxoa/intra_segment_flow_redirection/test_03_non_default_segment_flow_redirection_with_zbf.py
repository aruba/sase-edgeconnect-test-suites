import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_intra_segment_flow_redirection,
    pytest.mark.test_03_non_default_segment_flow_redirection_with_zbf
]
class TestNonDefaultSegmentFLowRedirectionWithZBF(VxoaIntraSegmentFlowRedirectionVrfTemp, TestCase):
    """
    VXOA-58540: Validate flow redirection interaction with ZBF in non-default segment + both appliances lan intf's in same zone.
                Validate flow redirection interaction with ZBF in non-default segment + both appliances lan intf's in different zones
    author: gboga
    Feature: intra_segment_flow_redirection
    test steps:
                1. Run the setup test case before running this test case.
                2. update same non default segment and same non default zone in deployment pages for Appliances A,B,D
                3. configure the vrrp in non default segment
                4. send ssh traffic from TGD to TGA
                5. verify the flows with same Non default zones on A,B,D
                6. update same non default segment and different non default zone in deployment pages for Appliances A,B and D
                7. create firewall policy rule between non default zones under non default segment.
                8. send ssh traffic from TGD to TGA
                9. verify the flows with different Non default zones on A, B(A and B will have same zone) and D
    supported version: 9.4.1
    """
    def init(self):

        self.map_name = "map1"
        self.default_segment_id = 0
        self.red_segment_id = self.get_segment_id(self.red_segment)
        self.default_segment_default_zone_id = self.get_zone_id_vrf(segment_name=self.default_segment, zone_name=self.default_zone)
        self.red_segment_default_zone_id = self.get_zone_id_vrf(segment_name=self.red_segment, zone_name=self.default_zone)
        self.red_segment_red_zone_id = self.get_zone_id_vrf(segment_name=self.red_segment, zone_name=self.red_zone)
        self.red_segment_green_zone_id = self.get_zone_id_vrf(segment_name=self.red_segment, zone_name=self.green_zone)
        self.expected_flow_details_with_same_zones = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Redirected From', 'value': self.drive_data["flow_redirect_ips"][1]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': self.red_zone + ' (%s)' % self.red_segment_red_zone_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': self.red_zone + ' (%s)' % self.red_segment_red_zone_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'Yes'}
        ]

        self.expected_flow_details_with_different_zones = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Redirected From', 'value': self.drive_data["flow_redirect_ips"][1]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': self.green_zone + ' (%s)' % self.red_segment_green_zone_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': self.red_zone + ' (%s)' % self.red_segment_red_zone_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured','value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'Yes'}
        ]


    def test_03_non_default_segment_flow_redirection_with_zbf(self):

        self.init()
        self.step.genStep('Validate flow redirection interaction with ZBF in red segment + appliances A, B and D lan interface with same red zone')
        for sp in [self.sps[0],self.sps[1], self.sps[3]]:
            output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            # logger.info(self.output)
            if output["modeIfs"][0]["ifName"] == "lan0":
                output["modeIfs"][0]["applianceIPs"][0]["vrf"] = self.red_segment_id
                output["modeIfs"][0]["applianceIPs"][1]["vrf"] = self.red_segment_id
                output["modeIfs"][0]["applianceIPs"][0]["zone"] = self.red_segment_red_zone_id
                output["modeIfs"][0]["applianceIPs"][1]["zone"] = self.red_segment_red_zone_id
                appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=output, sp=sp)
        time.sleep(120)
        self.step.genStep('Remove vrrp on appliance A and B')
        self.removeVRRPByRest(self.sps[0:2])
        self.step.genInfo("Configure vrrp on appliance A and B in %s segment. B is master and A is backup" % self.red_segment)
        self.configVRRPByRest(self.vrrp_cfg)
        time.sleep(120)
        self.step.genInfo("validate without optimization policy rule expect default rules")
        self.step.genInfo("send ssh traffic from TGD to TGA")
        self.sshLogin(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=22, multiple_details=True, expected_flow_details=self.expected_flow_details_with_same_zones))
        self.abortSshLogin(self.tgs[1])

        self.step.genStep('Validate flow redirection interaction with ZBF in red segment + appliances A, D lan interface with red and green zone')

        output = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[3])
        # logger.info(self.output)
        if output["modeIfs"][0]["ifName"] == "lan0":
            output["modeIfs"][0]["applianceIPs"][0]["vrf"] = self.red_segment_id
            output["modeIfs"][0]["applianceIPs"][1]["vrf"] = self.red_segment_id
            output["modeIfs"][0]["applianceIPs"][0]["zone"] = self.red_segment_green_zone_id
            output["modeIfs"][0]["applianceIPs"][1]["zone"] = self.red_segment_green_zone_id
            appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=output, sp=self.sps[3])
        time.sleep(120)
        self.addSecurityPolicy_vrf(src_zone=self.green_zone, dst_zone=self.red_zone, src_segment=self.red_segment, dst_segment=self.red_segment, action="allow")
        time.sleep(120)
        self.step.genInfo("send ssh traffic from TGD to TGA")
        self.sshLogin(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=22, multiple_details=True, expected_flow_details=self.expected_flow_details_with_different_zones))
        self.abortSshLogin(self.tgs[1])

    def tearDown(self):
        try:
            self.abortSshLogin(self.tgs[1])
            for sp in [self.sps[0],self.sps[1], self.sps[3]]:
                output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
                # logger.info(self.output)
                if output["modeIfs"][0]["ifName"] == "lan0":
                    output["modeIfs"][0]["applianceIPs"][0]["vrf"] = self.default_segment_id
                    output["modeIfs"][0]["applianceIPs"][1]["vrf"] = self.default_segment_id
                    output["modeIfs"][0]["applianceIPs"][0]["zone"] = self.default_segment_default_zone_id
                    output["modeIfs"][0]["applianceIPs"][1]["zone"] = self.default_segment_default_zone_id
                    appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=output, sp=sp)
            self.step.genInfo("Configure vrrp on appliance A and B in %s segment. B is master and A is backup" % self.default_segment)
            self.configVRRPByRest(self.vrrp_cfg)
            self.step.genStep('Close all tg sessions')
            list(map(lambda x: x.close(), self.tgs))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




