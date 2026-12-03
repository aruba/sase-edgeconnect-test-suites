import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_intra_segment_flow_redirection,
    pytest.mark.test_05_flow_redirection_auto_optimization_with_default_non_default_segment
]
class TestFLowRedirectionAutoOptimizationWithDefaultNonDefaultSegment(VxoaIntraSegmentFlowRedirectionVrfTemp, TestCase):
    """
    VXOA-58540: Validate flow redirection interaction with auto-optimization in default segment.
                Validate flow redirection interaction with auto-optimization in non-default segment
    author: gboga
    Feature: intra_segment_flow_redirection
    test steps:
                1. Run the setup test case before running this test case.
                2. update overlay match criteria rule to Deny.
                3. send ssh traffic from TGD to TGA
                4. validate flows in flows page.
                5. update deployment page with Non default segment
                6. configure the vrrp in non default segment
                7. send ssh traffic from TGD to TGA
                8. validate flows in flows page.
    supported version: 9.4.1
    """
    def init(self):

        self.priority_value = 'default'
        self.map_name = "map1"
        self.default_segment_id = 0
        self.red_segment_id = self.get_segment_id(self.red_segment)
        self.default_segment_default_zone_id = self.get_zone_id_vrf(segment_name=self.default_segment, zone_name=self.default_zone)
        self.red_segment_default_zone_id = self.get_zone_id_vrf(segment_name=self.red_segment, zone_name=self.default_zone)
        self.expected_flow_details_with_auto_opt_default = [
            # {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': self.priority_value},
            # {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': self.map_name},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Redirected From', 'value': self.drive_data["flow_redirect_ips"][1]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': self.default_zone + ' (%s)' % self.default_segment_default_zone_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': self.default_zone + ' (%s)' % self.default_segment_default_zone_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'Yes'}
        ]

        self.expected_flow_details_with_auto_opt_non_default = [
            # {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': self.priority_value},
            # {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': self.map_name},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Redirected From', 'value': self.drive_data["flow_redirect_ips"][1]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.red_segment + ' (%s)' % self.red_segment_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': self.default_zone + ' (%s)' % self.red_segment_default_zone_id},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': self.default_zone + ' (%s)' % self.red_segment_default_zone_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured','value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'Yes'}
        ]
        self.overlay_acl_deny = {
            "match": {"overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":false,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}
        }
        self.overlay_acl_permit = {
            "match": {
                "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}
        }
        self.overlay_id = self.gmsrest.get_overlay_id(self.BIO)

    def test_05_flow_redirection_auto_optimization_with_default_non_default_segment(self):

        self.init()
        self.step.genStep('validate flow redirection auto optimization with default segment')
        self.step.genStep('Update overlay acl rule with deny option')
        self.gmsrest.updateOverlay(self.overlay_id, data=self.overlay_acl_deny)
        time.sleep(120)
        self.step.genInfo("send ssh traffic from TGD to TGA")
        self.sshLogin(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=22, multiple_details=True, expected_flow_details=self.expected_flow_details_with_auto_opt_default))
        self.abortSshLogin(self.tgs[1])
        self.step.genStep('validate flow redirection auto optimization with non default segment')
        self.step.genStep('update deployment page for Appliances A,B,D with red segment and default zone')
        for sp in [self.sps[0], self.sps[1], self.sps[3]]:
            output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            # logger.info(self.output)
            if output["modeIfs"][0]["ifName"] == "lan0":
                output["modeIfs"][0]["applianceIPs"][0]["vrf"] = self.red_segment_id
                output["modeIfs"][0]["applianceIPs"][1]["vrf"] = self.red_segment_id
                output["modeIfs"][0]["applianceIPs"][0]["zone"] = self.red_segment_default_zone_id
                output["modeIfs"][0]["applianceIPs"][1]["zone"] = self.red_segment_default_zone_id
                appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=output, sp=sp)
        time.sleep(120)
        self.step.genStep('Remove vrrp on appliance A and B')
        self.removeVRRPByRest(self.sps[0:2])
        self.step.genInfo("Configure vrrp on appliance A and B in %s segment. B is master and A is backup" % self.red_segment)
        self.configVRRPByRest(self.vrrp_cfg)
        time.sleep(120)
        self.step.genInfo("send ssh traffic from TGD to TGA")
        self.sshLogin(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=22, multiple_details=True, expected_flow_details=self.expected_flow_details_with_auto_opt_non_default))
        self.abortSshLogin(self.tgs[1])

    def tearDown(self):
        try:
            self.abortSshLogin(self.tgs[1])
            self.step.genStep('Update overlay acl rule with permit option')
            self.gmsrest.updateOverlay(self.overlay_id, data=self.overlay_acl_permit)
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




