import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_esw_1463,
    pytest.mark.test_03_vrrp_verify_when_lan_interfaces_in_different_non_default_segments
]
class test03VrrpVerifyWhenLanInterfacesInDifferentNonDefaultSegments(SystemVxoaVRRPTempESW1463, TestCase):
    """
    Steps:--
        1. Update Deployment Profile for ECVA & ECVB with link-local IP Address and with diff segments
        2. Configure VRRP when LAN Interfaces are configured with link local IP
        3. Verify if router with higher priority is selected as Master and lower priority router becomes backup router
        4. Shutdown master vrrp router interface and verify if traffic is switched to backup router

    Jira Id :-- VXOA-79788
    author: vikas
    Category/group:VRRP
    Feature:VRRP
    CFD: TE-1357
    Supported version: <redacted-ip>


    """
    def setUp(self):
        self.init()
        self.ecva_expected_state = self.drive_data['vrrp_states'][0]
        self.ecvb_expected_state = self.drive_data['vrrp_states'][1]
        self.ecva_lan0_temp_ip = self.drive_data['temp_link_local_ips'][0]
        self.ecvb_lan0_temp_ip = self.drive_data['temp_link_local_ips'][1]
        self.segments_used = self.drive_data['all_segments']
        self.expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone', 'value': 'Default'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone', 'value': 'Default'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
             'value': self.segments_used[0]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
             'value': self.segments_used[1]}
        ]
        self.tgc_subnet = self.get_network_address(self.tb_params['ecvc-lan0-ip'],'24')
        self.tga_subnet = self.get_network_address(self.tb_params['ecva-lan0-ip'], '24')

    def test_03_vrrp_verify_when_lan_interfaces_in_different_non_default_segments(self):
        self.step.genStep("Update Deployment for ecva and ecvb")
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, ip_update=True, interfaces=['lan0'],
                                           ips=[self.ecva_lan0_temp_ip], vrfs=[self.segments_used[0]], zone_update=True)
        self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False, ip_update=True, interfaces=['lan0'],
                                           ips=[self.ecvb_lan0_temp_ip], vrfs=[self.segments_used[0]], zone_update=True)
        self.update_deployment_profile_vrf(sp=self.sps[2], all_update=False, interfaces=['lan0'],
                                           vrfs=[self.segments_used[1]], zone_update=True)

        self.step.genStep("Configure VRRP when LAN Interfaces are configured with link local IP")
        self.configVRRPByRest(sp=0,vipaddr=self.tb_params['VRRP_LAN_IP'] +'/24' ,priority=int(self.master_prirority))
        self.configVRRPByRest(sp=1, vipaddr=self.tb_params['VRRP_LAN_IP'] +'/24' ,priority=int(self.backup_prirority))
        self.verifyVRRPConfigByRest(sp=0,vipaddr=self.tb_params['VRRP_LAN_IP'] +'/24' ,priority=int(self.master_prirority))
        self.verifyVRRPConfigByRest(sp=1, vipaddr=self.tb_params['VRRP_LAN_IP'] +'/24' ,priority=int(self.backup_prirority))
        self.step.genInfo("Waiting for assigning master & backup")
        time.sleep(100)
        self.step.genStep(
            "Verify if router with higher priority is selected as Master and lower priority router becomes backup router")
        self.ecva_vrrp_state = self.getVRRPByRest(sp=0)[0]['mode']
        assert_true(self.ecva_vrrp_state == self.ecva_expected_state,
                    'ECVA is not selected as Master even having more priority than ECVB')
        self.ecvb_vrrp_state = self.getVRRPByRest(sp=1)[0]['mode']
        assert_true(self.ecvb_vrrp_state == self.ecvb_expected_state,
                    'ECVB is not selected as Backup even having less priority than ECVA')

        self.step.genStep("Add DNAT Rule, add security policy & Enable Subnet Sharing")
        self.addIntersegment_DNAT(src_segment=self.segments_used[0], dst_segment=self.segments_used[1],
                                  dst_ip=self.tgc_subnet + '/24')

        self.step.genStep("Add firewall Zone Policies")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default",
                                   src_segment=self.segments_used[0], dst_segment=self.segments_used[1], action="allow")
        self.enableSubnetSharing_vrf()
        time.sleep(30)
        self.step.genStep("Shutdown master vrrp router interface and verify if traffic is switched to backup router")
        self.step.genInfo("Send traffic")
        self.send_traffic(src_sess=self.tgs['tgsess'], dst_ip=self.tb_params['TG2_DPIP'])
        self.verify_flows(sp=self.sps[0], src_ip=self.tb_params['TG8_DPIP'],
                              dst_ip=self.tb_params['TG2_DPIP'], expected_flow_data=self.expected_flow_details)

        self.step.genInfo("Bring down the lan0 interface of the ECVA & Verify the traffic switchover")
        self.spsessions[0].execute("interface lan0 shut")
        self.step.genInfo("Waiting for 20 seconds for lan interface to go down")
        time.sleep(20)
        self.verify_flows(sp=self.sps[1], src_ip=self.tb_params['TG8_DPIP'],
                          dst_ip=self.tb_params['TG2_DPIP'], expected_flow_data=self.expected_flow_details)
        self.step.genInfo("Check if the flows stopped or not on ECVA")
        time.sleep(20)
        self.resetFlows(spsessions=[self.spsessions[0]])
        self.verify_flows(sp=self.sps[0], src_ip=self.tb_params['TG8_DPIP'],expected=0,
                          dst_ip=self.tb_params['TG2_DPIP'], expected_flow_data=self.expected_flow_details)

        self.step.genStep("Bring Up the lan0 interface of ECVA & verify traffic switchover & ECVA status to master")
        self.spsessions[0].execute("no interface lan0 shut")
        self.step.genInfo("Waiting for 20 seconds for lan interface to come Up")
        time.sleep(20)
        self.verify_flows(sp=self.sps[0], src_ip=self.tb_params['TG8_DPIP'],
                          dst_ip=self.tb_params['TG2_DPIP'], expected_flow_data=self.expected_flow_details)
        self.step.genInfo("Check if the flows stopped or not on ECVB")
        time.sleep(40)
        self.resetFlows(spsessions=[self.spsessions[1]])
        self.verify_flows(sp=self.sps[1], src_ip=self.tb_params['TG8_DPIP'], expected=0,
                          dst_ip=self.tb_params['TG2_DPIP'], expected_flow_data=self.expected_flow_details)
        self.abortTraffic(only_source=True)
        self.ecva_vrrp_state = self.getVRRPByRest(sp=0)[0]['mode']
        assert_true(self.ecva_vrrp_state == self.ecva_expected_state,
                    'ECVA is not selected as Master even having more priority than ECVB')

    def tearDown(self):
        try:
            self.spsessions[0].execute("no interface lan0 shut")
            self.deleteIntersegment_DNAT(segment=self.segments_used[0])
            self.del_security_policies(src_seg=self.segments_used[0], dst_seg=self.segments_used[1])
            self.step.genStep("Remove VRRP Config and Deployment Profile Changes on ECVA & ECVB")
            self.deleteVRRP(sp=0)
            self.deleteVRRP(sp=1)
            self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, ip_update=True, interfaces=['lan0'],
                                               ips=[self.tb_params['ecva-lan0-ip']], vrfs=['Default'],
                                               zone_update=True)
            self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False, ip_update=True, interfaces=['lan0'],
                                               ips=[self.tb_params['ecvb-lan0-ip']], vrfs=['Default'],
                                               zone_update=True)
            self.update_deployment_profile_vrf(sp=self.sps[2], all_update=False, interfaces=['lan0'], vrfs=["Default"]
                                               , zone_update=True)
            self.abortTraffic(only_source=True)
            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
