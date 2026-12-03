import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_intra_segment_flow_redirection,
    pytest.mark.test_08_default_segment_flow_redirection_with_cli_cmds_reboot
]
class TestDefaultSegmentFLowRedirectionWithCLICmdsReboot(VxoaIntraSegmentFlowRedirectionVrfTemp, TestCase):
    """
    VXOA-58540: Validate configuration persistency across reboot of the appliance
                Validate flow redirection functionality post reboot of the appliance
                Validate flow redirection by disable/enable (cli) with both default and non-default segment
    author: gboga
    Feature: intra_segment_flow_redirection
    test steps:
                1. disable and enable the flow redirection using cli commands.
                2. Reboot the appliance A and B check the configuration is persistent
                3. send ssh traffic from TGD to TGA
                4. validate the flows.
    supported version: 9.4.1
    """
    def init(self):

        self.default_segment_id = 0
        self.red_segment_id = self.get_segment_id(self.red_segment)
        self.default_segment_default_zone_id = self.get_zone_id_vrf(segment_name=self.default_segment, zone_name=self.default_zone)
        self.red_segment_default_zone_id = self.get_zone_id_vrf(segment_name=self.red_segment, zone_name=self.default_zone)
        self.map_name = "map1"
        self.expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.underlay_tunnels[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Redirected From', 'value': self.drive_data["flow_redirect_ips"][1]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.default_segment + ' (%s)' % self.default_segment_id},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Configured', 'value': 'Yes'},
            {'section': 'Optimization', 'sub_section': 'Optimization', 'flow_field': 'TCP Acceleration Status', 'value': 'Yes'}]

        self.flow_redirection_interface = self.drive_data["flow_redirection_interface"][0]
        self.flow_redirection_data = {
            # SP
            '0': {
                "flow_redir": True,
                "interface": self.flow_redirection_interface,
                "peerIPStatusList": [
                    {
                        "peerIP": self.drive_data["flow_redirect_ips"][1]
                    }
                ],
                "wait_time": 50
            },
            '1': {
                "flow_redir": True,
                "interface": self.flow_redirection_interface,
                "peerIPStatusList": [
                    {
                        "peerIP": self.drive_data["flow_redirect_ips"][0]
                    }
                ],
                "wait_time": 50
            }
        }
        self.expected_flow_redirection_config = {'peerIPStatusList': [], 'flow_redir': False, 'wait_time': 50, 'interface': self.flow_redirection_interface}

    def reboot_appliance(self):
        for i in range(0, 2):
            self.allspsessions[i].execute('wr m')
            self.allspsessions[i].execute('reboot')
            session.waitForAppliancesToReboot([self.allspsessions[i]])
        time.sleep(50)
        self.allspsessions = [ApplianceSession(x) for x in self.sps[0:2]]

    def test_08_default_segment_flow_redirection_with_cli_cmds_reboot(self):

        self.init()
        self.step.genStep('update red segment in deployment pages of appliances A, B and D')
        for sp in [self.sps[0],self.sps[1], self.sps[3]]:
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

        self.step.genInfo("disable the flow redirection on appliances A and B using cli commands in red segment.")
        self.removeFlowRedirectionUsingCLI(self.allspsessions[0], self.drive_data["flow_redirect_ips"][1])
        self.removeFlowRedirectionUsingCLI(self.allspsessions[1], self.drive_data["flow_redirect_ips"][0])

        appa_output = applianceGetBySp(RestURL.FLOW_REDIRECTION_CONFIG, self.sps[0])
        appb_output = applianceGetBySp(RestURL.FLOW_REDIRECTION_CONFIG, self.sps[1])
        self.verifyFlowRedirectionConfig(appa_output, self.expected_flow_redirection_config)
        self.verifyFlowRedirectionConfig(appb_output, self.expected_flow_redirection_config)

        self.step.genInfo("enable the flow redirection on appliances A and B using cli commands.")
        self.configFlowRedirectionUsingCLI(self.allspsessions[0], self.flow_redirection_interface, self.drive_data["flow_redirect_ips"][1], wait_time=60)
        self.configFlowRedirectionUsingCLI(self.allspsessions[1], self.flow_redirection_interface, self.drive_data["flow_redirect_ips"][0], wait_time=60)

        self.verifyClusterState(0, self.flow_redirection_interface)
        self.step.genStep('update default segment in deployment pages of appliances A, B and D')
        for sp in [self.sps[0], self.sps[1], self.sps[3]]:
            output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            # logger.info(self.output)
            if output["modeIfs"][0]["ifName"] == "lan0":
                output["modeIfs"][0]["applianceIPs"][0]["vrf"] = self.default_segment_id
                output["modeIfs"][0]["applianceIPs"][1]["vrf"] = self.default_segment_id
                output["modeIfs"][0]["applianceIPs"][0]["zone"] = self.default_segment_default_zone_id
                output["modeIfs"][0]["applianceIPs"][1]["zone"] = self.default_segment_default_zone_id
                appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=output, sp=sp)
        time.sleep(120)
        self.step.genStep('Remove vrrp on appliance A and B')
        self.removeVRRPByRest(self.sps[0:2])
        self.step.genInfo("Configure vrrp on appliance A and B in %s segment. B is master and A is backup" % self.default_segment)
        self.configVRRPByRest(self.vrrp_cfg)
        time.sleep(120)

        self.step.genInfo("disable the flow redirection on appliances A and B using cli commands in default segment.")
        self.removeFlowRedirectionUsingCLI(self.allspsessions[0], self.drive_data["flow_redirect_ips"][1])
        self.removeFlowRedirectionUsingCLI(self.allspsessions[1], self.drive_data["flow_redirect_ips"][0])

        appa_output = applianceGetBySp(RestURL.FLOW_REDIRECTION_CONFIG, self.sps[0])
        appb_output = applianceGetBySp(RestURL.FLOW_REDIRECTION_CONFIG, self.sps[1])
        self.verifyFlowRedirectionConfig(appa_output, self.expected_flow_redirection_config)
        self.verifyFlowRedirectionConfig(appb_output, self.expected_flow_redirection_config)

        self.step.genInfo("enable the flow redirection on appliances A and B using cli commands.")
        self.configFlowRedirectionUsingCLI(self.allspsessions[0], self.flow_redirection_interface, self.drive_data["flow_redirect_ips"][1], wait_time=60)
        self.configFlowRedirectionUsingCLI(self.allspsessions[1], self.flow_redirection_interface, self.drive_data["flow_redirect_ips"][0], wait_time=60)
        self.verifyClusterState(0, self.flow_redirection_interface)

        self.step.genInfo("Reboot appliances A and B")
        self.reboot_appliance()
        self.verifyClusterState(0, self.flow_redirection_interface)
        self.step.genInfo("send ssh traffic from TGD to TGA")
        self.sshLogin(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.dst_ip, sp=self.sp1, port=22, multiple_details=True, expected_flow_details=self.expected_flow_details))
        self.abortSshLogin(self.tgs[1])

    def tearDown(self):
        try:
            self.abortSshLogin(self.tgs[1])
            self.step.genStep('update default segment in deployment pages of appliances A, B and D')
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
            self.step.genInfo("Configure flow redirection on appliance A and B")
            self.configFlowRedirection(self.flow_redirection_data)
            self.step.genStep('Close all tg sessions')
            list(map(lambda x: x.close(), self.tgs))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




