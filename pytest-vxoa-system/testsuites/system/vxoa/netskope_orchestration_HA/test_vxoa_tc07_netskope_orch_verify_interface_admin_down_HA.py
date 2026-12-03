import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_netskope_orch_HA,
    pytest.mark.test_vxoa_tc07_netskope_orch_verify_interface_admin_down_HA,
    pytest.mark.netskope_orch_sanity
]
class test_vxoa_tc07_netskope_orch_verify_interface_admin_down_HA(SystemNetskopeOrchTemp, TestCase):
    """
    Netskope Orhestration - Verification of Tunnel Interface Down.
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +

    1. Initializing Tunnel Names
    2. Get the The Discovered POP IPs
    3. Configure Netskope Interface Labels Primary - LTE ,Secondary - INET1 & Backup - INET2,INET3
    4. Verify the state of Primary Third Party Tunnels Formed
    5. Verify the state of Secondary Third Party Tunnels Formed
    6. Verify the state of Backup Third Party Tunnels Formed
    7. Enable Netskope IPSLA with Loopback Orch Label as Source Interface
    8. Check if all IPSLA comes UP
    9. Send Traffic from TGA2 to Internet
    10. Verify if the Traffic has Expected Flow Details.
    11. Making ECVA Wan Interface Down & checking if traffic flows through ECVB Wan POrt Tunnel (
    INET3_N1)
    12. Making ECVB WAN2 Down - Checking if traffic flows through ECVB WAN3 HA Tunnel
    13. Making ECVA WAN1 UP  - Check if Traffic flows on ECVA Primary N1
    14. Unshut all Wan ports
    15. Disable IPSLA
    """
    def test_vxoa_tc07_netskope_orch_verify_interface_admin_down_HA(self):
        b_ha_labels = self.netskope_backup_labels + ['INET3']
        time.sleep(30)

        self.step.genStep('########### Initializing Tunnel Names ###################')
        down_tunnel1 = "ThirdParty_Netskope_" + self.netskope_primary_labels[0] + "_Primary_N1"
        down_tunnel2 = "ThirdParty_Netskope_" +'INET3'+ "_Backup_N1"

        expected_tunnel1 = "ThirdParty_Netskope_" +'INET3'+ "_Backup_N1"
        expected_tunnel2 = "ThirdParty_Netskope_" +'INET4' + "_Backup_N1"


        try:
            #self.disc_ips = self.get_discovered_netskope_ips(appliances=self.HA_apps,
            # expected=True)
            self.configure_netskope(primary_labels=self.netskope_primary_labels,
                                secondary_labels=self.netskope_secondary_labels,
                                backup_labels=b_ha_labels)
            for label in b_ha_labels:
                tunnel = "ThirdParty_Netskope_" + label + "_Backup_N1"
                flag1 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel,
                                                        expected_admin_status='up',
                                                        expected_oper_status='Up - Active')
                tunnel = "ThirdParty_Netskope_" + label + "_Backup_N2"
                flag2 = self.check_passthrough_tunnel_state(sps=[self.sps[0]], tunnel=tunnel,
                                                        expected_admin_status='up',
                                                        expected_oper_status='Up - Active')

            self.configure_netskope_ipsla(source_int=self.loopback_orch_label)
            time.sleep(200)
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
            self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                                src_type='tg',
                                dst_type='internet', https=True, http_int='eth1', url=self.url1,
                                curl_count=10)
            time.sleep(5)
            output1 = self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1,
                                        dst_domain=self.flow_dst_ip1, port=self.ports[0],
                                        sp=self.sp1, multiple_details=True,
                                        expected_flow_details=expected_flow_details1,
                                        ended_flow=True, end_time='5m')

            assert (output1) is True

            self.resetFlows()

            self.step.genStep("############## Making ECVA Wan Interface Down "
                              "& checking if traffic flows through ECVB Wan POrt Tunnel (INET3_N1")
            # INTERFACE ECVA WAN1,WAN2,WAN3 DOWN
            self.netskope_appliance_interface_shut(self.sps[0],['wan1','wan2','wan3'])
            time.sleep(20)
            self.check_ipsla_state(sp=self.sp1, expected_status="Down", dest_tunnel=down_tunnel1)
            self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=down_tunnel1,
                                            expected_admin_status='up',
                                            expected_oper_status='Down - IP SLA Disabled')
            time.sleep(20)

            self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                                src_type='tg',
                                dst_type='internet', https=True, http_int='eth1', url=self.url6,
                                curl_count=50)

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

            # self.step.genStep(
            #     "################# Making ECVB WAN2 Down - Checking if traffic flows through ECVB "
            #     "WAN3 HA Tunnel")
            #
            # self.netskope_appliance_interface_shut(self.sps[1], ['wan2'])
            # time.sleep(60)
            # self.check_ipsla_state(sp=self.sp1, expected_status="Down", dest_tunnel=down_tunnel2)
            # self.check_passthrough_tunnel_state(sps=[self.sp1], tunnel=down_tunnel2,
            #                                     expected_admin_status='up',
            #                                     expected_oper_status='Down - IP SLA Disabled')
            # time.sleep(60)
            # self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
            #                     src_type='tg',
            #                     dst_type='internet', https=True, http_int='eth1', url=self.url3,
            #                     curl_count=10)
            #
            # expected_flow_details = [
            #     {'section': 'General',
            #      'sub_section': 'Route',
            #      'flow_field': 'WAN routing',
            #      'value': expected_tunnel2
            #      }
            # ]
            # assert_true(
            #     self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip3,
            #                           dst_domain=self.flow_dst_ip3,
            #                           port=self.ports[0], sp=self.sp1, multiple_details=True,
            #                           expected_flow_details=expected_flow_details, ended_flow=True,
            #                           end_time='5m'))
            self.validate_http_traffic()
            self.resetFlows()

            self.step.genStep(
                "######### Making ECVA WAN1 UP  - Check if Traffic flows on ECVA Primary N1")
            self.netskope_appliance_interface_no_shut(self.sps[0], ['wan1'])
            time.sleep(60)
            self.check_ipsla_state(sp=self.sp1, expected_status="Up",dest_tunnel=down_tunnel1)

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
            self.step.genStep("######### Unshut all wan ports ###########")
            self.netskope_appliance_interface_no_shut(self.sps[0], ['wan1','wan2','wan3'])
            self.netskope_appliance_interface_no_shut(self.sps[1], ['wan2'])
            self.step.genStep("######### Disable Netskope IPSLA ###########")
            self.enable_netskope_ipsla(enable=False)
            time.sleep(60)



