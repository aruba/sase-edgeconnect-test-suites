import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_netskope_orch,
    pytest.mark.test_vxoa_tc07_netskope_orch_verify_tunnels_admin_down,
    pytest.mark.netskope_orch_sanity
]
class test_vxoa_tc07_netskope_orch_verify_tunnels_admin_down(SystemNetskopeOrchTemp, TestCase):
    """
    Verify Netskope IPSec Tunnels and toggle admin state of the tunnels
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +

    STEPS:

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
    11. Making first tunnel - Primary N1 down & checking if trafficflows through Primary N2.
    12. Making second tunnel - Primary N2 Down checking Traffic flows through Secondary N1.
    13. Making Third tunnel - Secondary N1 Down checking if traffic flows through Secondary N2.
    14. Making Fourth tunnel - Secondary N2 Down checking if traffic flows through Backup N1.
    15. Making Fifth tunnel - Backup N1 Down checking if traffic flows through Backup N2.
    16. Making 1st tunnel Primary N1 up - Check if Traffic flows on Primary N1.
    17. Disable IPSLA

    """
    def test_vxoa_tc07_netskope_orch_verify_tunnels_admin_down(self):
        time.sleep(30)

        self.step.genStep('########### Initializing Tunnel Names ###################')

        down_tunnel1 = "ThirdParty_Netskope_" + self.netskope_primary_labels[0]+ "_Primary_N1"
        down_tunnel2 = "ThirdParty_Netskope_" + self.netskope_primary_labels[0]+ "_Primary_N2"
        down_tunnel3 = "ThirdParty_Netskope_" + self.netskope_secondary_labels[0] + "_Secondary_N1"
        down_tunnel4 = "ThirdParty_Netskope_" + self.netskope_secondary_labels[0] + "_Secondary_N2"
        down_tunnel5 = "ThirdParty_Netskope_" + self.netskope_backup_labels[0] + "_Backup_N1"

        expected_tunnel1 = "ThirdParty_Netskope_" + self.netskope_primary_labels[0]+ "_Primary_N2"
        expected_tunnel2 = "ThirdParty_Netskope_" + self.netskope_secondary_labels[0] + \
                           "_Secondary_N1"
        expected_tunnel3 = "ThirdParty_Netskope_" + self.netskope_secondary_labels[0] + \
                           "_Secondary_N2"
        expected_tunnel4 = "ThirdParty_Netskope_" + self.netskope_backup_labels[0] + "_Backup_N1"
        expected_tunnel5 = "ThirdParty_Netskope_" + self.netskope_backup_labels[0] + "_Backup_N2"

        try:
            self.step.genStep("######### Get the The Discovered POP IPs #############")
            self.disc_ips = self.get_discovered_netskope_ips(appliances=self.HA_apps, expected=True)

            self.step.genStep("########## Configure Netskope Interface Labels Primary - LTE , "
                              "Secondary - INET1 & Backup - INET2 ############### ")
            self.configure_netskope(primary_labels=self.netskope_primary_labels,
                                secondary_labels=self.netskope_secondary_labels,
                                backup_labels=self.netskope_backup_labels)

            time.sleep(300)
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
                assert (flag1, flag2)

            self.step.genStep("############ Verify the state of Secondary Third Party Tunnels "
                                  "Formed ########")

            for label in self.netskope_secondary_labels:
                tunnel = "ThirdParty_Netskope_" + label + "_Secondary_N1"
                flag1 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel,
                                                                expected_admin_status='up',
                                                                expected_oper_status='Up - Active')
                tunnel = "ThirdParty_Netskope_" + label + "_Secondary_N2"
                flag2 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel,
                                                                expected_admin_status='up',
                                                                expected_oper_status='Up - Active')
                assert (flag1, flag2)

            self.step.genStep(
                    "############ Verify the state of Backup Third Party Tunnels Formed "
                    "########")

            for label in self.netskope_backup_labels:
                    tunnel = "ThirdParty_Netskope_" + label + "_Backup_N1"
                    flag1 = self.check_passthrough_tunnel_state(sps=[self.sps[0], self.sps[1]],
                                                                tunnel=tunnel,
                                                                expected_admin_status='up',
                                                                expected_oper_status='Up - Active')
                    tunnel = "ThirdParty_Netskope_" + label + "_Backup_N2"
                    flag2 = self.check_passthrough_tunnel_state(sps=[self.sps[0], self.sps[1]],
                                                                tunnel=tunnel,
                                                                expected_admin_status='up',
                                                                expected_oper_status='Up - Active')
                    assert (flag1, flag2)

            if flag1 is False or flag2 is False:
                sys.exit("Aborting suite run as netskope Tunnels are not Established. Refer the README.txt File"
                     " to Remove any stray configs on the netskope cloud ")
            else:
                pass

            self.step.genStep(
                "######### Enable Netskope IPSLA with Loopback Orch Labela as Source  "
                "Interface #############")
            self.configure_netskope_ipsla(source_int=self.loopback_orch_label)

            self.step.genStep("######### Check if all IPSLA comes UP #############")
            self.check_ipsla_state(sp=self.sp1, expected_status="Up")

            expected_flow_details1 = [
                {'section': 'General',
                'sub_section': 'Route',
                'flow_field': 'WAN routing',
                'value': down_tunnel1
                }
            ]

            self.step.genStep(" ############## Send Traffic from TGA2 to Internet ###########")
            self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                                src_type='tg',
                                dst_type='internet', https=True, http_int='eth1', url=self.url1,
                                curl_count=10)
            # self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
            #                 src_type='tg', dst_type='internet', wget=True, url=self.url1)
            time.sleep(5)

            self.step.genStep("######### Verify if the Traffic has Expected Flow Details ########")

            output1 = self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1,
                                        dst_domain=self.flow_dst_ip1, port=self.ports[0],
                                        sp=self.sp1, multiple_details=True,
                                        expected_flow_details=expected_flow_details1,
                                        ended_flow=True, end_time='5m')

            assert (output1) is True

            self.resetFlows()

            self.step.genStep("############## Making first tunnel - Primary N1 down & checking if "
                          "trafficflows through Primary N2 ##########")
            self.change_tunnel_state(sp=self.sp1, tunnel_alias=down_tunnel1, state="down",
                                 thirdparty_tunnel=True)
            time.sleep(20)
            self.check_ipsla_state(sp=self.sp1, expected_status="Down", dest_tunnel=down_tunnel1)
            self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=down_tunnel1,
                                            expected_admin_status='down',
                                            expected_oper_status='Down - IP SLA Disabled')
            time.sleep(20)

            self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                                src_type='tg',
                                dst_type='internet', https=True, http_int='eth1', url=self.url6,
                                curl_count=10)
            # self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
            #                 src_type='tg', dst_type='internet', wget=True, url=self.url6)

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

            self.step.genStep("################## Making second tunnel - Primary N2 Down checking "
                              "Traffic flows through Secondary N1 ############")
            self.change_tunnel_state(sp=self.sp1, tunnel_alias=down_tunnel2, state="down",
                                 thirdparty_tunnel=True)
            time.sleep(60)
            self.check_ipsla_state(sp=self.sp1, expected_status="Down", dest_tunnel=down_tunnel2)
            self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=down_tunnel2,
                                            expected_admin_status='down',
                                            expected_oper_status='Down - IP SLA Disabled')
            time.sleep(60)
            self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                                src_type='tg',
                                dst_type='internet', https=True, http_int='eth1', url=self.url2,
                                curl_count=10)

            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'WAN routing',
                 'value': expected_tunnel2
                 }
            ]

            assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2,
                                              dst_domain=self.flow_dst_ip2, port=self.ports[0],
                                              sp=self.sp1, multiple_details=True,
                                              expected_flow_details=expected_flow_details,
                                              ended_flow=True, end_time='5m'))
            self.resetFlows()

            self.step.genStep(
                "################# Making Third tunnel - Secondary N1 Down checking if traffic "
                "flows through Secondary N2 ####################")
            self.change_tunnel_state(sp=self.sp1, tunnel_alias=down_tunnel3, state="down",
                                     thirdparty_tunnel=True)
            time.sleep(60)
            self.check_ipsla_state(sp=self.sp1, expected_status="Down", dest_tunnel=down_tunnel3)
            self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=down_tunnel3,
                                                expected_admin_status='down',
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
                 'value': expected_tunnel3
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
                "################## Making Fourth tunnel - Secondary N2 Down checking if traffic "
                "flows through Backup N1")

            self.change_tunnel_state(sp=self.sp1, tunnel_alias=down_tunnel4, state="down",
                                     thirdparty_tunnel=True)
            time.sleep(60)
            self.check_ipsla_state(sp=self.sp1, expected_status="Down", dest_tunnel=down_tunnel4)
            self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=down_tunnel4,
                                                expected_admin_status='down',
                                                expected_oper_status='Down - IP SLA Disabled')
            time.sleep(60)
            self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                                src_type='tg',
                                dst_type='internet', https=True, http_int='eth1', url=self.url4,
                                curl_count=10)

            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'WAN routing',
                 'value': expected_tunnel4
                 }
            ]
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip4,
                                      dst_domain=self.flow_dst_ip4,
                                      port=self.ports[0], sp=self.sp1, multiple_details=True,
                                      expected_flow_details=expected_flow_details, ended_flow=True,
                                      end_time='5m'))
            self.validate_http_traffic()
            self.resetFlows()

            self.step.genStep(
                "################## Making Fifth tunnel - Backup N1 Down checking if traffic flows"
                " through Backup N2")

            self.change_tunnel_state(sp=self.sp1, tunnel_alias=down_tunnel5, state="down",
                                     thirdparty_tunnel=True)
            time.sleep(60)
            self.check_ipsla_state(sp=self.sp1, expected_status="Down", dest_tunnel=down_tunnel5)
            self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=down_tunnel4,
                                                expected_admin_status='down',
                                                expected_oper_status='Down - IP SLA Disabled')
            time.sleep(60)
            self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                                src_type='tg',
                                dst_type='internet', https=True, http_int='eth1', url=self.url5,
                                curl_count=10)

            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'WAN routing',
                 'value': expected_tunnel5
                 }
            ]
            assert_true(
                self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip5,
                                      dst_domain=self.flow_dst_ip5,
                                      port=self.ports[0], sp=self.sp1, multiple_details=True,
                                      expected_flow_details=expected_flow_details, ended_flow=True,
                                      end_time='5m'))
            self.validate_http_traffic()
            self.resetFlows()

            self.step.genStep(
                "######### Making 1st tunnel Primary N1 up - Check if Traffic flows on Primary "
                "N1 ######### ")
            self.change_tunnel_state(sp=self.sp1, tunnel_alias=down_tunnel1, state="up",
                                     thirdparty_tunnel=True)
            time.sleep(60)
            i = 0
            while i < 5:
                try:
                    self.step.genStep(
                        "######### Verify if IPSLA States are UP : Loop %s #######" % i)
                    self.check_ipsla_state(sp=self.sp1, expected_status="Up",
                                           dest_tunnel=down_tunnel1)
                    break
                except Exception as e:
                    self.step.genInfo("Exception is %s" % e)
                    time.sleep(60)
                    i += 1
            self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=down_tunnel1,
                                                expected_admin_status='up',
                                                expected_oper_status='Up - Active')
            time.sleep(60)
            self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                                src_type='tg',
                                dst_type='internet', https=True, http_int='eth1', url=self.url6,
                                curl_count=10)

            expected_flow_details = [
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'WAN routing',
                 'value': down_tunnel1
                 }
            ]

            assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip6,
                                              dst_domain=self.flow_dst_ip6, port=self.ports[0],
                                              sp=self.sp1,
                                              multiple_details=True,
                                              expected_flow_details=expected_flow_details,
                                              ended_flow=True, end_time='5m'))

            self.validate_http_traffic()


        finally:
            self.step.genInfo("Tear down started.")
            self.change_tunnel_state(sp=self.sp1, tunnel_alias=down_tunnel1, state="up",
                                     thirdparty_tunnel=True)
            self.change_tunnel_state(sp=self.sp1, tunnel_alias=down_tunnel2, state="up",
                                     thirdparty_tunnel=True)
            self.change_tunnel_state(sp=self.sp1, tunnel_alias=down_tunnel3, state="up",
                                     thirdparty_tunnel=True)
            self.change_tunnel_state(sp=self.sp1, tunnel_alias=down_tunnel4, state="up",
                                     thirdparty_tunnel=True)
            self.change_tunnel_state(sp=self.sp1, tunnel_alias=down_tunnel5, state="up",
                                     thirdparty_tunnel=True)


            self.enable_netskope_ipsla(enable=False)
            time.sleep(60)



