import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_netskope_orch_HA,
    pytest.mark.systemtest_netskope_orch_mini_HA,
    pytest.mark.test_vxoa_tc02_netskope_orch_verify_tunnels_default_setting_HA
]
class test_vxoa_tc02_netskope_orch_verify_tunnels_default_setting_HA(SystemNetskopeOrchTemp, TestCase):
    """
    Netskope tunnel verification with HA  with default setting.
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +

    STEPS:
    1. Get The Discovered POP IPs.
    2. Configure Netskope Interface Labels Primary - LTE ,Secondary - INET1 & Backup - INET2
    3. Verify the state of Primary Third Party Tunnels Formed
    4. Verify the state of Secondary Third Party Tunnels Formed
    5. Verify the state of Backup Third Party Tunnels Formed
    6. Send Traffic from TGA2 to Internet
    7. Verify if the Traffic has Expected Flow Details
    """
    def test_vxoa_tc02_netskope_orch_verify_tunnels_default_setting_HA(self):
        time.sleep(30)

        self.step.genStep("######### Get the The Discovered POP IPs #############")
        self.disc_ips = self.get_discovered_netskope_ips(appliances=self.HA_apps, expected=True)

        self.step.genStep("########## Configure Netskope Interface Labels Primary - LTE , "
                          "Secondary - INET1 & Backup - INET2 ############### ")
        self.configure_netskope(primary_labels=self.netskope_primary_labels,
                                secondary_labels=self.netskope_secondary_labels,
                                backup_labels=self.netskope_backup_labels)
        try:
            self.step.genStep("############ Verify the state of Primary Third Party Tunnels Formed "
                              "########")
            for label in self.netskope_primary_labels:
                tunnel = "ThirdParty_Netskope_" + label + "_Primary_N1"
                flag1 = self.check_passthrough_tunnel_state(sps=[self.sps[0],self.sps[1]],
                                                            tunnel=tunnel,
                                                            expected_admin_status='up',
                                                            expected_oper_status='Up - Active')
                tunnel = "ThirdParty_Netskope_" + label + "_Primary_N2"
                flag2 = self.check_passthrough_tunnel_state(sps=[self.sps[0],self.sps[1]],
                                                            tunnel=tunnel,
                                                            expected_admin_status='up',
                                                            expected_oper_status='Up - Active')
            assert (flag1, flag2)

            self.step.genStep("############ Verify the state of Secondary Third Party Tunnels "
                              "Formed ########")
            for label in self.netskope_secondary_labels:
                tunnel = "ThirdParty_Netskope_" + label + "_Secondary_N1"
                flag1 = self.check_passthrough_tunnel_state(sps=[self.sps[0],self.sps[1]],
                                                            tunnel=tunnel,
                                                            expected_admin_status='up',
                                                            expected_oper_status='Up - Active')
                tunnel = "ThirdParty_Netskope_" + label + "_Secondary_N2"
                flag2 = self.check_passthrough_tunnel_state(sps=[self.sps[0],self.sps[1]],
                                                            tunnel=tunnel,
                                                            expected_admin_status='up',
                                                            expected_oper_status='Up - Active')
            assert (flag1, flag2)

            self.step.genStep("############ Verify the state of Backup Third Party Tunnels Formed "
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

        except Exception as e:
            sys.exit(
                "Aborting suite run as netskope Tunnels are not Established. Refer the README.txt File"
                " to Remove any stray configs on the netskope cloud ")

        expected_tunnel1 = "ThirdParty_Netskope_" + self.netskope_primary_labels[0] + "_Primary_N1"
        expected_flow_details1 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': expected_tunnel1
             }
        ]

        self.step.genStep(" ############## Send Traffic from TGA2 to Internet ###########")
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False,
                            src_type='tg',
                            dst_type='internet', https=True, http_int='eth1', url=self.url1,
                            curl_count=50)
        time.sleep(5)
        self.step.genStep("######### Verify if the Traffic has Expected Flow Details ########")
        output1 = self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1,
                                            dst_domain=self.flow_dst_ip1, port=self.ports[0],
                                            sp=self.sp1, multiple_details=True,
                                            expected_flow_details=expected_flow_details1,
                                            ended_flow=True, end_time='5m')
        assert (output1) is True