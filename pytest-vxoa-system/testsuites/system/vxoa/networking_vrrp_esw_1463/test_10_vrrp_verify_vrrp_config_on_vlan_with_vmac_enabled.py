import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.networking_vrrp_esw_1463,
    pytest.mark.test_10_vrrp_verify_vrrp_config_on_vlan_with_vmac_enabled
]
class test10VrrpVerifyVrrpWithVmacEnabled(SystemVxoaVRRPTempESW1463, TestCase):
    """
    Steps:--
        1. Update Deployment Profile for ECVA & ECVB with link-local IP Address and segments
        2. Enable the Vrrp Vmac on the ECVA & ECVB
        3. Configure VRRP when LAN Interfaces are configured with link local IP & Verify mac address
        4. Shutdown master vrrp router interface and verify if traffic is switched to backup router

    Jira Id :-- VXOA-79795
    author: vikas
    Category/group:VRRP
    Feature:VRRP
    CFD: TE-1357
    Supported version: <redacted-ip>


    """
    def setUp(self):
        self.init()
        self.ecva_lan0_temp_ip = self.drive_data['temp_link_local_ips'][0]
        self.ecvb_lan0_temp_ip = self.drive_data['temp_link_local_ips'][1]
        self.segments_used = self.drive_data['all_segments']
        self.zones_used = self.drive_data['all_zones']
        self.expected_flow_details = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Source Zone',
             'value': self.zones_used[0]},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Flow Dest Zone',
             'value': self.zones_used[1]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment',
             'value': self.segments_used[0]},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment',
             'value': self.segments_used[1]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'}
        ]
        self.tgc_subnet = self.get_network_address(self.tb_params['ecvc-lan0-ip'],'24')

    def test_10_vrrp_verify_vrrp_config_on_vlan_with_vmac_enabled(self):
        self.step.genStep("Update Deployment for ecva and ecvb")
        self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False,ip_update=True,
                                           ips=[self.ecva_lan0_temp_ip], interfaces=['lan0'],
                                           vrfs=[self.segments_used[0]], zone_update=True, zones=[self.zones_used[0]])
        self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False, interfaces=['lan0'],ip_update=True,
                                           ips=[self.ecvb_lan0_temp_ip], vrfs=[self.segments_used[0]],
                                           zone_update=True, zones=[self.zones_used[0]])
        self.update_deployment_profile_vrf(sp=self.sps[2], all_update=False, interfaces=['lan0'],
                                           vrfs=[self.segments_used[1]], zone_update=True, zones=[self.zones_used[1]])
        time.sleep(60)
        self.step.genStep("Enable VRRP Vmac on ECVA & ECVB")
        self.spsessions[0].execute("vrrp vmac enable")
        self.spsessions[1].execute("vrrp vmac enable")
        self.step.genStep("Configure VRRP when LAN Interfaces are configured with link local IP")
        self.configVRRPByRest(sp=0,vipaddr=self.tb_params['VRRP_LAN_IP'] +'/24' ,priority=int(self.master_prirority))
        self.configVRRPByRest(sp=1, vipaddr=self.tb_params['VRRP_LAN_IP'] +'/24' ,priority=int(self.backup_prirority))
        self.step.genInfo("Waiting for assigning master & backup")
        time.sleep(60)
        self.step.genStep("Verify if mac address assigned is not same as physical mac address of Lan0 interface")
        self.vrrp_mac_add = "00:00:5e:00"
        self.ecva_vrrp_data = self.getVRRPByRest(sp=0)[0]['vmac']
        assert_true(self.vrrp_mac_add in self.ecva_vrrp_data,
                    'ECVA has not assigned vrrp multicast mac address even after enabling vmac')
        self.ecvb_vrrp_data = self.getVRRPByRest(sp=1)[0]['vmac']
        assert_true(self.vrrp_mac_add in self.ecvb_vrrp_data,
                    'ECVB has not assigned vrrp multicast mac address even after enabling vmac')

        self.step.genStep("Add DNAT Rule, add security policy & Enable Subnet Sharing")
        self.addIntersegment_DNAT(src_segment=self.segments_used[0], dst_segment=self.segments_used[1],
                                  dst_ip=self.tgc_subnet + '/24')
        self.step.genStep("Add firewall Zone Policies")
        self.addSecurityPolicy_vrf(src_zone=self.zones_used[0], dst_zone=self.zones_used[1],
                                   src_segment=self.segments_used[0], dst_segment=self.segments_used[1], action="allow")
        self.step.genStep("Enabling Subnet Sharing")
        self.enableSubnetSharing_vrf()

        self.step.genStep("Shutdown master vrrp router interface and verify if traffic is switched to backup router")
        self.step.genInfo("Send traffic")
        self.send_traffic(src_sess=self.tgs['tgsess'], dst_ip=self.tb_params['TG2_DPIP'])
        time.sleep(20)
        self.verify_flows(sp=self.sps[0], src_ip=self.tb_params['TG8_DPIP'],
                              dst_ip=self.tb_params['TG2_DPIP'], expected_flow_data=self.expected_flow_details)

        self.step.genInfo("Bring down the lan0 interface of the ECVA & Verify the traffic switchover")
        self.spsessions[0].execute("interface lan0 shut")
        self.step.genInfo("Waiting for 20 seconds for lan interface to go down")
        time.sleep(20)
        self.verify_flows(sp=self.sps[1], src_ip=self.tb_params['TG8_DPIP'],
                          dst_ip=self.tb_params['TG2_DPIP'], expected_flow_data=self.expected_flow_details)
        self.spsessions[0].execute("no interface lan0 shut")
        self.abortTraffic(only_source=True)

    def tearDown(self):
        try:
            self.spsessions[0].execute("no interface lan0 shut")
            self.step.genStep("Remove VRRP Config and Deployment Profile Changes on ECVA & ECVB")
            self.deleteVRRP(sp=0)
            self.deleteVRRP(sp=1)
            self.update_deployment_profile_vrf(sp=self.sps[0], all_update=False, ip_update=True, interfaces=['lan0'],
                                               ips=[self.tb_params['ecva-lan0-ip']], vrfs=['Default'],
                                               zone_update=True)
            self.update_deployment_profile_vrf(sp=self.sps[1], all_update=False, ip_update=True, interfaces=['lan0'],
                                               ips=[self.tb_params['ecvb-lan0-ip']], vrfs=['Default'],
                                               zone_update=True)
            self.update_deployment_profile_vrf(sp=self.sps[2], all_update=False, zone_update=True, zones=['Default'],
                                       interfaces=["lan0"],vrfs=['Default'])
            self.deleteIntersegment_DNAT(segment=self.segments_used[0])
            self.del_security_policies(src_seg=self.segments_used[0], dst_seg=self.segments_used[1])
            self.abortTraffic(only_source=True)
            self.spsessions[0].execute("vrrp vmac disable")
            self.spsessions[1].execute("vrrp vmac disable")
            self.step.genInfo('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
