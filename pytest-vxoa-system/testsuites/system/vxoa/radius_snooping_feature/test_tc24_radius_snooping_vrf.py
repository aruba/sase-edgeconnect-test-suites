import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.radius_snooping,
    pytest.mark.test_tc24_radius_snooping_vrf
]
class TestTC24RadiusSnoopingVRF(SystemVxoaRadiusSnoopingFeatureTemp, SystemVxoaVRFTemp, TestCase):
    """
    VXOA-73496: Verify radius snooping with segmentation enabled.
    author: rbaranwal
    Test Steps:
        1. Assuming Clearpass is configured with Users, Roles, Enforcement Profiles and Policies.
        2. Assuming Access Point is pre configured.
        3. Enable Segmentation
        4. Assign vrfs to the sub interfaces on appliances.
        5. connect windows VM1 to access point - wifi, Verify the snooped radius attributes on appliance with tunbug gu4 command.
        6. connect windows VM2 to access point - wifi, Verify the snooped radius attributes on appliance with tunbug gu4 command.
        7. Create BIO with match criteria user name.
        8. Start traffic from windows VM1.
        9. Verify flow exists and the user details tab is populated in flow.
        10. Start traffic from windows VM2.
        11. Verify flow exists and the user details tab is populated in flow.

    Topology:
        Win VM1[client] --------- Access Point ------ ECVA---------wanem----------ECVC------Switch -------TGC1[Server]
                                  /                                                  \
                                /                                                     \
                Win VM2[client]                                                    ClearPass Server
    Supported VXOA version: 9.4.2+
    Feature:                Radius Snooping
    Keyword:                Radius Snooping
    Category/Group:         radius_snooping

    """
    def init(self):
        pass

    def test_tc24_radius_snooping_vrf(self):
        self.vrf_init()
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=["lan1"], vrfs=["red"])
        self.update_deployment_profile_vrf(self.sps[2], only_vrf_update=True, interfaces=["lan2", "lan0"], vrfs=["red", "red"])

        self.update_sub_int_vrf(self.sps[0], interface="lan1", vlan=27, new_vrf="red")
        self.update_sub_int_vrf(self.sps[0], interface="lan1", vlan=37, new_vrf="red")
        self.add_route_vrf(sps=[self.sps[2]], prefix=(lab_credentials.get('ip_1162') + "/24"), nexthop=(lab_credentials.get('ip_0966')), interface="lan0", metric=50, dir="ANY", vrf="red")

        self.user_vlan = self.allocated_vlans[0]
        self.user_wifi = self.wifi_names[0]
        src_ip = []
        # Enable Segmentation awareness
        cmd = "user-profile segmentation enable"
        self.spsession[self.appliances[0]].execute(cmd)

        for i in [0, 1]:
            self.connect_wlan_on_windowsVM(self.windows_sess[i], self.user_wifi)
            self.verify_wlan_state(self.windows_sess[i], "connected")
            src_ip.append(self.get_network_adapter_ip(self.windows_sess[i], adapter_name="Wireless LAN adapter Wi-Fi"))
            # VXOA-70476: With both the appliances getting authenticated simultaneously, cache entries get jumbled up
            # Below sleep time can be reduced /removed, once the issue is fixed.
            # if i == 0:
            #     self.step.genInfo("Going to sleep for 300 secs.")
            #     time.sleep(360)
        cmd = "route add %s mask %s %s" % (
        self.tg_client1_route1[0], self.tg_client1_route1[1], self.tg_client1_route1[2])
        self.windows_sess[0].execute(cmd)
        cmd = "route add %s mask %s %s" % (
        self.tg_client2_route1[0], self.tg_client2_route1[1], self.tg_client2_route1[2])
        self.windows_sess[1].execute(cmd)
        learned_cache = self.parse_radius_learned_cache(self.spsession[self.appliances[0]])
        i = 0
        vrf_data = "red"
        for user in [self.user1, self.user2]:
            self.verify_user_details_in_cache(learned_cache,
                                              exp_vals={"User Name": user['name'], "User Role": user['role'],
                                                        "User MAC": user['mac'], "User Group": user['group'],
                                                        "User Vlan": user['vlan'], "User Device": user['device'],
                                                        "VRF": vrf_data, "User IP": src_ip[i],
                                                        "State": "Active"})
            i += 1

        self.createBIO_withUserAttrs(user_name=self.user1['name'])
        self.applyBIO(BIO=self.BIO, sps=[self.sps[0], self.sps[2]])
        self.change_overlay_order()
        self.step.genInfo("Sleep for 120 secs for changes to take effect")
        time.sleep(120)
        self.verifyTunnelsUpCount(self.spsession[self.appliances[0]], 3)
        # start iperf3 server on TG TG-C1, send traffic from windows VM1
        self.startIperf3ServerOnLinux(self.tg_server, port=self.ports[0])
        self.sendTrafficFromWndowsVM(self.windows_sess[0], self.tg_server['datapath_ip'], self.ports[0], protocol="tcp")
        # Verify Flow Details
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'Route',
            'flow_field': 'Tx Action',
            'value': "to_%s_%s" % (self.appliances[1], self.BIO)
        },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Name',
                'value': self.user1['name']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Role',
                'value': self.user1['role']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Vlan',
                'value': self.user1['vlan']
            },
            # {
            #     'section': 'User Details',
            #     'sub_section': 'Source User Details',
            #     'flow_field': 'User Device',
            #     'value': self.user1['device']
            # },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User MAC',
                'value': self.user1['mac']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Group',
                'value': self.user1['group']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'Effective User Role',
                'value': self.user1['role']
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'Effective User Role',
                'value': 'default'
            }
        ]
        assert_true(self.verifyFlowDetail(src_ip=src_ip[0], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sps[0], port=self.ports[0], multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.stopTrafficFromWindowsVM(self.windows_sess[0])
        self.stopTrafficFromLinux(self.tg_server)

        # start iperf3 server on TG TG-C1, send traffic from windows VM2
        self.startIperf3ServerOnLinux(self.tg_server, port=self.ports[0])
        self.sendTrafficFromWndowsVM(self.windows_sess[1], self.tg_server['datapath_ip'], self.ports[0], protocol="tcp")
        # Verify Flow Details
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'Route',
            'flow_field': 'Tx Action',
            'value': "to_%s_%s" % (self.appliances[1], 'Default')
        },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Name',
                'value': self.user2['name']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Role',
                'value': self.user2['role']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Vlan',
                'value': self.user2['vlan']
            },
            # {
            #     'section': 'User Details',
            #     'sub_section': 'Source User Details',
            #     'flow_field': 'User Device',
            #     'value': self.user2['device']
            # },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User MAC',
                'value': self.user2['mac']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Group',
                'value': self.user2['group']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'Effective User Role',
                'value': self.user2['role']
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'Effective User Role',
                'value': 'default'
            }
        ]
        assert_true(self.verifyFlowDetail(src_ip=src_ip[1], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sps[0], port=self.ports[0], multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.stopTrafficFromWindowsVM(self.windows_sess[1])
        self.stopTrafficFromLinux(self.tg_server)

    def tearDown(self):
        self.update_sub_int_vrf(self.sps[0], interface="lan1", vlan=27, new_vrf="Default")
        self.update_sub_int_vrf(self.sps[0], interface="lan1", vlan=37, new_vrf="Default")
        self.delete_segments()
        self.disable_vrf()
        cmd = "user-profile delete all"
        self.spsession[self.appliances[0]].execute(cmd)
        cmd = "user-profile radius-snooping enable"
        self.spsession[self.appliances[0]].execute(cmd)
        bio_id = self.get_overlay_id(self.BIO)
        if bio_id:
            self.nepk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
            self.nepk2 = self.gmsrest.getAppliancesNepk(self.sps[2]['name'])
            self.gmsrest.removeApplyOverlay(nepk=self.nepk1, overlayid=bio_id)
            self.gmsrest.removeApplyOverlay(nepk=self.nepk2, overlayid=bio_id)
            self.gmsrest.delOverlays(id=bio_id)
        self.stopTrafficFromWindowsVM(self.windows_sess[0])
        self.stopTrafficFromWindowsVM(self.windows_sess[1])
        self.stopTrafficFromLinux(self.tg_server)
        for winsess in self.windows_sess:
            cmd = "route delete %s" % self.tg_client1_route1[0]
            winsess.execute(cmd)
            self.disconnect_wlan_on_windowsVM(winsess)