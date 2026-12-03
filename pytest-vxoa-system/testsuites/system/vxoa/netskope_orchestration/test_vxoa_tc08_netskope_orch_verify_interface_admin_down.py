import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_netskope_orch,
    pytest.mark.test_vxoa_tc08_netskope_orch_verify_interface_admin_down,
    pytest.mark.netskope_orch_sanity
]
class test_vxoa_tc08_netskope_orch_verify_interface_admin_down(SystemNetskopeOrchTemp, TestCase):
    """
    Verify Netscope IPSec Tunnels and toggle Interface state of the tunnels.
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +

    STEP:
    1. Initializing Tunnel Names
    2. Get the The Discovered POP IPs
    3. Configure Netskope Interface Labels Primary - LTE ,Secondary - INET1 & Backup - INET2
    4. Verify the state of Primary Third Party Tunnels Formed
    5. Verify the state of Secondary Third Party Tunnels Formed
    6. Verify the state of Backup Third Party Tunnels Formed
    7. Enable Netskope IPSLA with Loopback Orch Label as Source Interface
    8. Check if all IPSLA comes UP
    9. Send Traffic from TGA2 to Internet
    10. Verify if the Traffic has Expected Flow Details.
    11. Making first tunnel - Primary tunnel WAN1 Interface Down & checking if traffic flows
    through Secondary N1
    12. Making second tunnel down - Secondary Wan interface WAN2 Down checking if traffic flows
    through Backup
    13. Making 1st tunnel WAN1 Primary up & WAN2 Secondary UP -Check if Traffic flows on Primary N1
    14. Disable IPSLA

    """
    def test_vxoa_tc08_netskope_orch_verify_interface_admin_down(self):
        time.sleep(30)

        self.step.genStep('########### Initializing Tunnel Names ###################')

        down_tunnel1 = "ThirdParty_Netskope_" + self.netskope_primary_labels[0]+ "_Primary_N1"
        down_tunnel2 = "ThirdParty_Netskope_" + self.netskope_secondary_labels[0] + "_Secondary_N1"

        expected_tunnel1 = "ThirdParty_Netskope_" + self.netskope_secondary_labels[0] + \
                           "_Secondary_N1"
        expected_tunnel2 = "ThirdParty_Netskope_" + self.netskope_backup_labels[0] + "_Backup_N1"


        try:
            self.step.genStep("######### Get the The Discovered POP IPs #############")
            self.disc_ips = self.get_discovered_netskope_ips(appliances=self.HA_apps, expected=True)

            self.step.genStep("########## Configure Netskope Interface Labels Primary - LTE , "
                              "Secondary - INET1 & Backup - INET2 ############### ")
            self.configure_netskope(primary_labels=self.netskope_primary_labels,
                                secondary_labels=self.netskope_secondary_labels,
                                backup_labels=self.netskope_backup_labels)
            self.step.genStep("############ Verify the state of Primary Third Party Tunnels Formed "
                              "########")
            for label in self.netskope_primary_labels:
                tunnel = "ThirdParty_Netskope_" + label + "_Primary_N1"
                flag1 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel,
                                                        expected_admin_status='up',
                                                        expected_oper_status='Up - Active')
                tunnel = "ThirdParty_Netskope_" + label + "_Primary_N2"
                flag2 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel,
                                                        expected_admin_status='up',
                                                        expected_oper_status='Up - Active')

            self.step.genStep(
                "######### Enable Netskope IPSLA with Loopback Orch Labela as Source  "
                "Interface #############")
            self.configure_netskope_ipsla(source_int=self.loopback_orch_label)

            self.step.genStep("######### Check if all IPSLA comes UP #############")
            self.check_ipsla_state(sp=self.sp1, expected_status="Up")

            if flag1 is False or flag2 is False:
                sys.exit("Aborting suite run as netskope Tunnels are not Established. Refer the README.txt File"
                     " to Remove any stray configs on the netskope cloud ")
            else:
                pass

            expected_flow_details1 = [
                {'section': 'General',
                'sub_section': 'Route',
                'flow_field': 'WAN routing',
                'value': down_tunnel1
                }
            ]

            self.step.genStep(" ############## Send Traffic from TGA2 to Internet ###########")
            # self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
            #                 src_type='tg', dst_type='internet', wget=True, url=self.url1)
            self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                                src_type='tg',
                                dst_type='internet', https=True, http_int='eth1', url=self.url1,
                                curl_count=10)
            time.sleep(5)

            self.step.genStep("######### Verify if the Traffic has Expected Flow Details ########")
            output1 = self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1,
                                        dst_domain=self.flow_dst_ip1, port=self.ports[0],
                                        sp=self.sp1, multiple_details=True,
                                        expected_flow_details=expected_flow_details1,
                                        ended_flow=True, end_time='5m')

            assert (output1) is True

            self.resetFlows()

            self.step.genStep("############## Making first tunnel - Primary tunnel WAN1 Interface "
                              "Down & checking if traffic flows through Secondary N1 ##########")
            # INTERFACE WAN1 DOWN
            self.netskope_appliance_interface_shut(self.sps[0],['wan1'])
            time.sleep(20)
            self.check_ipsla_state(sp=self.sp1, expected_status="Down", dest_tunnel=down_tunnel1)
            self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=down_tunnel1,
                                            expected_admin_status='up',
                                            expected_oper_status='Down - IP SLA Disabled')
            time.sleep(20)

            # self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
            #                 src_type='tg', dst_type='internet', wget=True, url=self.url6)
            self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                                src_type='tg',
                                dst_type='internet', https=True, http_int='eth1', url=self.url6,
                                curl_count=10)

            expected_flow_details = [
                {'section': 'General',
                'sub_section': 'Route',
                'flow_field': 'WAN routing',
                'value': expected_tunnel1
                }
            ]
            assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip6,
                                          dst_domain=self.flow_dst_ip6, port=self.ports[0],
                                          sp=self.sp1, multiple_details=True,
                                          expected_flow_details=expected_flow_details,
                                          ended_flow=True, end_time='5m'))
            self.resetFlows()
            self.configure_netskope_ipsla(source_int=self.loopback_orch_label)

            self.step.genStep(
                "################# Making second tunnel down - Secondary Wan interface WAN2 Down "
                "checking if traffic flows through Backup ##############")

            self.netskope_appliance_interface_shut(self.sps[0], ['wan2'])
            time.sleep(60)
            self.check_ipsla_state(sp=self.sp1, expected_status="Down", dest_tunnel=down_tunnel2)
            self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=down_tunnel2,
                                                expected_admin_status='up',
                                                expected_oper_status='Down - IP SLA Disabled')
            time.sleep(60)
            self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                                src_type='tg',
                                dst_type='internet', https=True, http_int='eth1', url=self.url3,
                                curl_count=10)

            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'WAN routing',
                 'value': expected_tunnel2
                 }
            ]
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip3,
                                      dst_domain=self.flow_dst_ip3,
                                      port=self.ports[0], sp=self.sp1, multiple_details=True,
                                      expected_flow_details=expected_flow_details, ended_flow=True,
                                      end_time='5m'))
            self.validate_http_traffic()
            self.resetFlows()

            self.step.genStep(
                "######### Making 1st tunnel WAN1 Primary up & WAN2 Secondary UP - Check if "
                "Traffic flows on Primary N1")
            self.netskope_appliance_interface_no_shut(self.sps[0], ['wan1','wan2'])
            time.sleep(60)
            # i = 0
            # while i < 5:
            #     try:
            #         self.step.genStep(
            #             "######### Verify if IPSLA States are UP : Loop %s #######" % i)
            #         self.check_ipsla_state(sp=self.sp1, expected_status="Up",
            #                                dest_tunnel=down_tunnel1)
            #         break
            #     except Exception as e:
            #         self.step.genInfo("Exception is %s" % e)
            #         time.sleep(60)
            #         i += 1
            self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=down_tunnel1,
                                                expected_admin_status='up',
                                                expected_oper_status='Up - Active')
            time.sleep(60)
            self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                                src_type='tg',
                                dst_type='internet', https=True, http_int='eth1', url=self.url4,
                                curl_count=10)

            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'WAN routing',
                 'value': down_tunnel1
                 }
            ]

            assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip4,
                                              dst_domain=self.flow_dst_ip4, port=self.ports[0],
                                              sp=self.sp1,
                                              multiple_details=True,
                                              expected_flow_details=expected_flow_details,
                                              ended_flow=True, end_time='5m'))

            self.validate_http_traffic()


        finally:
            self.step.genInfo("Tear down started.")
            self.netskope_appliance_interface_no_shut(self.sps[0], ['wan1','wan2'])
            self.enable_netskope_ipsla(enable=False)
            time.sleep(60)



