import time
import lab_credentials

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp
from api.common.generatetraffic import createSpecificTgInfos
from api.common.vrcli import *


class SystemVrfOrphanChildInterfaceTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a VRF template for Oprphan child interface testcases(basic testcases)
    author: Mayur Chavda
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.spa1 = self.sps[0]
        self.spa2 = self.sps[1]
        self.spb = self.sps[2]
        self.spc = self.sps[3]
        self.ecva_wanem_eth1 = self.tb_params['wanem-eth1']
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_src3 = self.drive_data['traffic_src'][2]
        self.traffic_src4 = self.drive_data['traffic_src'][3]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        self.traffic_dst3 = self.drive_data['traffic_dst'][2]
        self.traffic_dst4 = self.drive_data['traffic_dst'][3]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_src_ip3 = self.drive_data['flow_src_ip'][2]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.flow_dst_ip3 = self.drive_data['flow_dst_ip'][2]
        self.flow_dst_ip4 = self.drive_data['flow_dst_ip'][3]
        self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        self.dnat_dest_ip3 = self.drive_data["dnat_dest_ip"][2]
        self.dnat_dest_ip4 = self.drive_data["dnat_dest_ip"][3]

        self.loopback_int = self.drive_data["loopbacks"][0]
        self.loopback_ip_mask = self.drive_data["loopbacks"][1]
        self.Catchall = self.drive_data["BIO"][0]
        self.BIO1 = self.drive_data["BIO"][0]
        self.wan_labels_id = self.get_label_id()
        self.MPLS1 = self.wan_labels_id[self.drive_data['all_wan_labels'][0]]
        self.INET1 = self.wan_labels_id[self.drive_data['all_wan_labels'][2]]
        self.apply_vrf_interface1 = self.dep_interfaces[3]  # lan0
        self.apply_vrf_interface2 = self.dep_interfaces[5]  # lan1
        self.default_segment = self.all_segments[0]
        self.blue_segment = self.all_segments[3]
        self.red_segment = self.all_segments[1]
        self.green_segment = self.all_segments[2]
        self.blue_zone = self.drive_data['user_zones'][0]
        self.red_zone = self.drive_data['user_zones'][1]
        self.trust_zone = self.drive_data['user_zones'][0]
        self.untrust_zone = self.drive_data['user_zones'][1]
        self.untrust_lan_zone = self.drive_data['user_zones'][2]
        allZones = self.get_zones()
        zones = [allZones[i]['name'] for i in allZones]
        if self.trust_zone in zones:
            self.trust_zone_id = [key for key, val in allZones.items() if val['name'] == self.trust_zone][0]
        if self.untrust_zone in zones:
            self.untrust_zone_id = [key for key, val in allZones.items() if val['name'] == self.untrust_zone][0]
        # self.tgs_name=[self.traffic_src1, self.traffic_src2, self.traffic_src3, self.traffic_dst1, self.traffic_dst2, self.traffic_dst3, self.traffic_dst4, self.traffic_dst5, self.traffic_dst6]
        self.tgs_name = [self.traffic_src1, self.traffic_dst1]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.dst_sess1 = self.tgs[1]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip1 = self.tgs[1]['datapath_ip']
        self.traffic_src_sess = self.src_sess1
        self.traffic_dst_sess = self.dst_sess1
        self.wanem_names = [i for i in list(self.tb_components.keys()) if 'wanem' in i]
        self.internet_ip = '.'.join(self.tb_params['ecva1-wan1'].split(".")[:3]) + ".1"

        self.security_map_prio = 10
        self.ol_ecva1_catchall = "to_{}_{}".format(self.spa1['name'], self.Catchall)
        self.ol_ecva2_catchall = "to_{}_{}".format(self.spa2['name'], self.Catchall)
        self.ol_ecvb_catchall = "to_{}_{}".format(self.spb['name'], self.Catchall)
        self.ol_ecvc_catchall = "to_{}_{}".format(self.spc['name'], self.Catchall)
        self.ul_inet1_ecva_tunnel = "to_{}_INET1-INET1".format(self.spa1['name'])
        self.ul_inet1_ecvb_tunnel = "to_{}_INET1-INET1".format(self.spb['name'])
        self.pt_mpls1_catchall = "Passthrough_MPLS1_{}".format(self.Catchall)
        self.pt_inet1_catchall = "Passthrough_INET1_{}".format(self.Catchall)
        self.pt_mpls1_wan0 = "Passthrough_MPLS1_wan0"
        self.pass_through_unshaped = "pass-through-unshaped"
        self.pass_through = "pass-through"
        self.tga3_eth1_ip = self.tb_params['tga3-eth1']
        self.ecva1_lan2 = self.tb_params['ecva1-lan2']
        self.ecva2_lan2 = self.tb_params['ecva2-lan2']
        self.ecvc_wan2 = self.tb_params['ecvc-wan2']
        self.wanem_eth1 = self.tb_params['wanem-eth1']
        self.ha_link = self.drive_data['ha_link'][0]
        self.HA_appliances = [self.spa1['name'], self.spa2['name']]
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepk1 = [app['nePk'] for app in self.appliances if app['hostName'] == self.spa1['name']][0]
        self.nepk2 = [app['nePk'] for app in self.appliances if app['hostName'] == self.spa2['name']][0]
        self.nepk3 = [app['nePk'] for app in self.appliances if app['hostName'] == self.spb['name']][0]
        self.nepk4 = [app['nePk'] for app in self.appliances if app['hostName'] == self.spc['name']][0]
        self.nepks = [self.nepk1, self.nepk2, self.nepk3, self.nepk4]
        self.def_acl_prio = 1000  # self.drive_data["def_acl_prio"][0]  # "1000"
        self.def_route_map_prio = 20001  # self.drive_data["def_route_map_prio"][0]  # 20001
        self.vrrp_a1a2_ip = self.tb_params['VRRP_AB-IP']
        self.vrrp_rest_type = 'gms'
        self.ecva_vrrp_prio = int(self.drive_data['ecva_vrrp_priority'][0])
        self.ecvb_vrrp_prio = int(self.drive_data['ecvb_vrrp_priority'][0])
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.vrrp_a1a2_ip,
                    "adv_timer": 1,
                    "priority": self.ecva_vrrp_prio,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecva1_vrrp_by_default"
                }
            },
            '1': {
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.vrrp_a1a2_ip,
                    "adv_timer": 1,
                    "priority": self.ecvb_vrrp_prio,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecva2_vrrp_by_default"
                }
            }
        }

        self.vr_names = []
        self.VR1_G1 = self.tb_params["VR1-G1"]
        self.VR2_G1 = self.tb_params["VR2-G1"]
        self.VR4_G1 = self.tb_params["VR4-G1"]
        # self.vr_names = self.drive_data['vr_names']
        self.ipsec_password = self.drive_data["ipsec_password"][0]
        # self.Non_Def_vrf_names = self.drive_data["Non_default_vrf_names"]
        self.vti_ip_appliance = self.drive_data["vti_ip_appliance"]
        self.vti_ip_vr = self.drive_data["vti_ip_vr"]
        self.sp_router_id_10 = self.drive_data["sp_router_id"]
        self.vr_router_id_20 = self.drive_data["vr_router_id"]
        self.ospf_area = self.drive_data['ospf_area'][0]
        # self.tg_ip = self.drive_data["tg_ip"]
        self.sp_asn_no_100 = self.drive_data["bgp_asn_no"][0]
        self.vr_asn_no_200 = self.drive_data["bgp_asn_no"][1]
        self.default_ospf_rtmap = self.drive_data['ospf_rtmap'][0]
        self.default_subsh_rtmap = self.drive_data['subsh_rtmap'][0]
        self.default_bgp_inbound_rtmap = self.drive_data['bgp_inbound_rtmap'][0]
        self.default_bgp_outbound_rtmap = self.drive_data['bgp_outbound_rtmap'][0]
        self.config_custom_bgp_rtmaps = False
        self.config_custom_ospf_rtmaps = False
        self.config_mix_of_default_and_custom_bgp_rtmaps = False
        self.config_mix_of_default_and_custom_ospf_rtmaps = False
        self.custom_bgp_inbound_rtmaps = []
        self.custom_bgp_outbound_rtmaps = []
        self.custom_ospf_outbound_rtmaps = []
        self.exp_bgp_rts_on_sp = []
        self.curr_bgp_peers_cnt = 0  # Don't change this parameter, using this in addBgpPeers Method

        self.sp1_intf_to_default_vrf_vr = self.drive_data['sp1_intf_to_default_vrf_vr'][0]
        self.default_vrf_vr_intf_to_sp1 = self.drive_data['default_vrf_vr_intf_to_sp1'][0]
        self.sp_sub_intf_ip = self.drive_data["free_subnet_ip1"][0]
        self.vr_sub_intf_ip = self.drive_data["free_subnet_ip2"][0]
        self.vlan_100 = "100"
        self.update_dep_lan0_100 = [
            {
                "vrf": "Default",
                "zone": "Default",
                "label": "NoLabel",
                "ip": self.sp_sub_intf_ip,
                "vlan": self.vlan_100
            }]

        self.sp_sub_intf = self.sp1_intf_to_default_vrf_vr + "." + self.vlan_100
        self.vr_sub_intf = self.default_vrf_vr_intf_to_sp1 + "." + self.vlan_100
        self.rtrs = self.drive_data['rtrs']
        self.vrrp_state_master = self.drive_data['vrrp_state'][0]
        self.vrrp_state_backup = self.drive_data['vrrp_state'][1]
        self.vrrp_state_init = self.drive_data['vrrp_state'][2]

        self.vti_ip_nw = self.drive_data["vti_ip_nw"]
        self.vti_interface = self.drive_data["vti_interface"]
        self.hub_site = False
        self.external_ip = self.drive_data['external_ip'][0]

        self.ipsec_ecva2 = self.tb_params['PORTAL_ACCOUNT'] + '-' + 'VR2'
        self.ipsec_vr2 = self.tb_params['PORTAL_ACCOUNT'] + '-' + 'ECVA2'

        self.init()  # Testcase specific init will override this
        self.beyond9200 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0412')))
        self.beyond9000 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0386')))
        self.beyond9400 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0429')))
        self.beyond9600 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0444')))
        if self.beyond9200:
            self.priority_map_number = "65400"
        else:
            self.priority_map_number = "65500"
        if self.beyond9600:
            self.priority_map_number = "64200"
        if self.vr_names:
            self.vrs = createSpecificVRInfo(self.vr_names)
            self.step.genInfo("self.vrs %s" % self.vrs)
        self.step.genInfo("Completed Initial setup")

    def configVRRPByRest(self, sps=[], exp_cfg={}):
        self.step.genStep('Configure VRRP by rest call')
        for sp, name in enumerate(sps):
            vrrp_data = []
            if exp_cfg != {}:
                for key in exp_cfg[str(sp)]:
                    exp_vrrp = exp_cfg[str(sp)][str(key)]
                    vrrp_tmp = {
                        "pkt_trace": False,
                        "adv_timer": exp_vrrp['adv_timer'],
                        "preempt": exp_vrrp['preempt'],
                        "holddown": 10,
                        "auth": exp_vrrp['auth'],
                        "desc": exp_vrrp['desc'],
                        "enable": exp_vrrp['enable'],
                        "priority": exp_vrrp['priority'],
                        "vipaddr": exp_vrrp['vipaddr'],
                        "interface": exp_vrrp['interface'],
                        "groupId": exp_vrrp['group_id']
                    }
                    vrrp_data.append(vrrp_tmp)
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            if self.vrrp_rest_type == 'gms':
                add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.nepks[sp], vrrp_data)
            else:
                add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.sps[sp])
            self.step.genInfo(add_vrrp)

    def getLabel(self, sp, interface_type=None, label_name=None):
        '''
        This method is used to get the label id from label name and interface type
        :param sp:
        :param interface_type: interface type eg. lan/wan
        :param label_name: label name eg. "Data"/"MPLS1"
        '''
        label = None
        assert interface_type is not None, "interface type can't be None"
        tail_url = RestURL.INTERFACES_LABELS + "/" + interface_type
        lan_labels = applianceGetBySp(tail_url, sp)
        for lab_id, lab_name in list(lan_labels.items()):
            if lab_name == label_name:
                label_id = lab_id
                break
        return label_id

    def create_auto_opt_route_policies(self, spa):
        '''
        Adds a rule to map1,
        select protocol ICMP, TCP,UDP
        :return:
        '''
        self.step.genStep("post data to add new map1 to optimization policy")
        data_to_post = {"options": {"activeMap": "map1"}, "data": {"map1": {"prio":
                                                                                {"10": {"comment": "", "set": {
                                                                                    "0": {"payload_ena": True,
                                                                                          "proxy_type": "tcp-only",
                                                                                          "netmem_mode": 1,
                                                                                          "header_ena": True,
                                                                                          "adv_options": {
                                                                                              "wan_congestion_control": 2,
                                                                                              "wan_window_scale_factor": 8,
                                                                                              "slow_lan_threshold": 9,
                                                                                              "w2l_buf_max": 64000000,
                                                                                              "l2w_buf_max": 64000000,
                                                                                              "tcp_coalesce": 1,
                                                                                              "tcp_mss_cap": 1,
                                                                                              "tcp_lan_opt": 1,
                                                                                              "tcp_rpol_override": 1,
                                                                                              "tcp_auto_reset": 0,
                                                                                              "tcp_ibl": 0,
                                                                                              "tcp_e2efin": 1,
                                                                                              "tcp_slowlan_winpenalty": 1,
                                                                                              "tcp_lanside_wsfclamp": 0,
                                                                                              "tcp_persistdrop": 120,
                                                                                              "tcp_keepintvl": 30,
                                                                                              "tcp_keepcnt": 8,
                                                                                              "tcp_keepidle": 600}}},
                                                                                        "match": {"0": {"acl": "",
                                                                                                        "protocol": "icmp"}}},
                                                                                 "20": {"comment": "", "set": {
                                                                                     "0": {"payload_ena": True,
                                                                                           "proxy_type": "tcp-only",
                                                                                           "netmem_mode": 1,
                                                                                           "header_ena": True,
                                                                                           "adv_options": {
                                                                                               "wan_congestion_control": 2,
                                                                                               "wan_window_scale_factor": 8,
                                                                                               "slow_lan_threshold": 9,
                                                                                               "w2l_buf_max": 64000000,
                                                                                               "l2w_buf_max": 64000000,
                                                                                               "tcp_coalesce": 1,
                                                                                               "tcp_mss_cap": 1,
                                                                                               "tcp_lan_opt": 1,
                                                                                               "tcp_rpol_override": 1,
                                                                                               "tcp_auto_reset": 0,
                                                                                               "tcp_ibl": 0,
                                                                                               "tcp_e2efin": 1,
                                                                                               "tcp_slowlan_winpenalty": 1,
                                                                                               "tcp_lanside_wsfclamp": 0,
                                                                                               "tcp_persistdrop": 120,
                                                                                               "tcp_keepintvl": 30,
                                                                                               "tcp_keepcnt": 8,
                                                                                               "tcp_keepidle": 600}}},
                                                                                        "match": {"0": {"acl": "",
                                                                                                        "protocol": "tcp"}}},
                                                                                 "30": {"comment": "", "set": {
                                                                                     "0": {"payload_ena": True,
                                                                                           "proxy_type": "tcp-only",
                                                                                           "netmem_mode": 1,
                                                                                           "header_ena": True,
                                                                                           "adv_options": {
                                                                                               "wan_congestion_control": 2,
                                                                                               "wan_window_scale_factor": 8,
                                                                                               "slow_lan_threshold": 9,
                                                                                               "w2l_buf_max": 64000000,
                                                                                               "l2w_buf_max": 64000000,
                                                                                               "tcp_coalesce": 1,
                                                                                               "tcp_mss_cap": 1,
                                                                                               "tcp_lan_opt": 1,
                                                                                               "tcp_rpol_override": 1,
                                                                                               "tcp_auto_reset": 0,
                                                                                               "tcp_ibl": 0,
                                                                                               "tcp_e2efin": 1,
                                                                                               "tcp_slowlan_winpenalty": 1,
                                                                                               "tcp_lanside_wsfclamp": 0,
                                                                                               "tcp_persistdrop": 120,
                                                                                               "tcp_keepintvl": 30,
                                                                                               "tcp_keepcnt": 8,
                                                                                               "tcp_keepidle": 600}}},
                                                                                        "match": {"0": {"acl": "",
                                                                                                        "protocol": "udp"}}},
                                                                                 "10020": {"comment": "", "set": {
                                                                                     "0": {"payload_ena": True,
                                                                                           "proxy_type": "ssl",
                                                                                           "netmem_mode": 1,
                                                                                           "header_ena": True,
                                                                                           "adv_options": {
                                                                                               "wan_congestion_control": 2,
                                                                                               "wan_window_scale_factor": 8,
                                                                                               "slow_lan_threshold": 9,
                                                                                               "w2l_buf_max": 4000000,
                                                                                               "l2w_buf_max": 4000000,
                                                                                               "tcp_coalesce": 1,
                                                                                               "tcp_lan_opt": 1,
                                                                                               "tcp_rpol_override": 1,
                                                                                               "tcp_auto_reset": 0,
                                                                                               "tcp_mss_cap": 1,
                                                                                               "tcp_ibl": 0,
                                                                                               "tcp_e2efin": 1,
                                                                                               "tcp_slowlan_winpenalty": 1,
                                                                                               "tcp_persistdrop": 120,
                                                                                               "tcp_lanside_wsfclamp": 0,
                                                                                               "tcp_keepidle": 600,
                                                                                               "tcp_keepcnt": 8,
                                                                                               "tcp_keepintvl": 30}}},
                                                                                           "match": {"0": {"acl": "",
                                                                                                           "protocol": "tcp",
                                                                                                           "either_port": "443"}}},
                                                                                 "10070": {"comment": "", "set": {
                                                                                     "0": {"payload_ena": True,
                                                                                           "proxy_type": "tcp-only",
                                                                                           "netmem_mode": 1,
                                                                                           "header_ena": True,
                                                                                           "adv_options": {
                                                                                               "wan_congestion_control": 2,
                                                                                               "wan_window_scale_factor": 8,
                                                                                               "slow_lan_threshold": 9,
                                                                                               "w2l_buf_max": 4000000,
                                                                                               "l2w_buf_max": 4000000,
                                                                                               "tcp_coalesce": 1,
                                                                                               "tcp_lan_opt": 1,
                                                                                               "tcp_rpol_override": 1,
                                                                                               "tcp_auto_reset": 0,
                                                                                               "tcp_mss_cap": 1,
                                                                                               "tcp_ibl": 0,
                                                                                               "tcp_e2efin": 1,
                                                                                               "tcp_slowlan_winpenalty": 1,
                                                                                               "tcp_persistdrop": 120,
                                                                                               "tcp_lanside_wsfclamp": 0,
                                                                                               "tcp_keepidle": 600,
                                                                                               "tcp_keepcnt": 8,
                                                                                               "tcp_keepintvl": 30}}},
                                                                                           "match": {"0": {"acl": "",
                                                                                                           "protocol": "tcp",
                                                                                                           "either_port": "9100"}}},
                                                                                 "65535": {"comment": "", "set": {
                                                                                     "0": {"payload_ena": True,
                                                                                           "proxy_type": "tcp-only",
                                                                                           "netmem_mode": 1,
                                                                                           "header_ena": True,
                                                                                           "adv_options": {
                                                                                               "wan_congestion_control": 2,
                                                                                               "wan_window_scale_factor": 8,
                                                                                               "slow_lan_threshold": 9,
                                                                                               "w2l_buf_max": 4000000,
                                                                                               "l2w_buf_max": 4000000,
                                                                                               "tcp_coalesce": 1,
                                                                                               "tcp_mss_cap": 1,
                                                                                               "tcp_lan_opt": 1,
                                                                                               "tcp_rpol_override": 1,
                                                                                               "tcp_auto_reset": 0,
                                                                                               "tcp_ibl": 0,
                                                                                               "tcp_e2efin": 1,
                                                                                               "tcp_slowlan_winpenalty": 1,
                                                                                               "tcp_lanside_wsfclamp": 0,
                                                                                               "tcp_persistdrop": 120,
                                                                                               "tcp_keepintvl": 30,
                                                                                               "tcp_keepcnt": 8,
                                                                                               "tcp_keepidle": 600}}},
                                                                                           "match": {"0": {"acl": ""}}}
                                                                                 }}}}
        appliancePostBySp(RestURL.OPTIMIZATION_MAPS, data_to_post, spa)

    def del_auto_opt_route_policies(self, spa):
        '''
        To delete added 10,20,30 priority rules in 'map1'.
        :param spa:
        :return:
        '''
        self.step.genStep("Delete optimization policies.")
        data_to_post = {
            "map1": {
                "10": "",
                "20": "",
                "30": ""
            }
        }
        appliancePostBySp(RestURL.OPTIMIZATION_MAP_DELETE, data_to_post, spa)

    def set_label(self, data={}):
        '''
        This method is used to post interface labels data to Orchestrator
        :param data: Interface labels data
        :return: None
        '''
        if data == {}:
            data = {"wan": {"1": {"name": "MPLS1", "active": 'true', "topology": 0},
                            "2": {"name": "INET1", "active": 'true', "topology": 0},
                            "3": {"name": "LTE", "active": 'true', "topology": 0},
                            "6": {"name": "MPLS2", "active": 'true', "topology": 0},
                            "7": {"name": "INET2", "active": 'true', "topology": 0}},
                    "lan": {"4": {"name": "Voice", "active": 'true', "topology": 0},
                            "5": {"name": "Data", "active": 'true', "topology": 0}}}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
        self.step.genInfo("Waiting for interface labels to get applied to appliances")
        time.sleep(60)
        self.step.genStep("Interface labels applied successfully to Appliances")

    def get_label_ids(self, labels=None):
        '''
        This method is used to get the label ids for label names
        :param labels: list of label names
        :return: list of label ids
        '''
        int_labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        lan_labels = int_labels["lan"]
        wan_labels = int_labels["wan"]
        label_ids = []
        for label in labels:
            for label_id, label_info in list(lan_labels.items()):
                if label == label_info['name']:
                    label_ids.append(label_id)
                    break
            for label_id, label_info in list(wan_labels.items()):
                if label == label_info['name']:
                    label_ids.append(label_id)
                    break
        return label_ids

    def interfaceConfig(self, sp, interface, state=True):
        '''
        To make interface admin down/up.
        :param sp:
        :param interface:
        :param state:True/False
        :return:
        '''
        self.step.genStep("{0} {1} interface on {2} apppliance".format(state, interface, sp['name']))
        interface_data = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp)
        int_data = copy.deepcopy(interface_data)
        for ind, info in enumerate(int_data['ifInfo']):
            if info['ifname'] == interface:
                int_data['ifInfo'][ind]['admin'] = state
        appliancePostBySp(RestURL.NETWORK_INTERFACES, int_data, sp)
        time.sleep(30)

    def getNepkId(self, sp):
        if sp['name'].endswith('a'):
            return self.nepk1
        elif sp['name'].endswith('b'):
            return self.nepk2

    def getPhysicalTunnels(self, sp, ul_tunnel="all"):
        self.step.genInfo("Get physical tunnels")
        nepk_id = self.getNepkId(sp)
        all_tunnels = getGmsRestSession(GmsRestURL.GMS_TUNNEL_UNDERLAY_TUNNELS_IDS % nepk_id)
        all_ul_tunnels = [tun for tun in all_tunnels if 'tunnel_' in tun]
        ul_tun_config = postGmsRestSession(GmsRestURL.GMS_TUNNEL_UNDERLAY_TUNNELS_CONFIG % nepk_id, all_ul_tunnels)
        if ul_tunnel == "all":
            return ul_tun_config
        else:
            for ind, val in enumerate(all_ul_tunnels):
                if ul_tun_config[val]['alias'] == ul_tunnel:
                    return val

    def addRoutePolicy(self, sp, priority=10, acl_name='ACL1', auto_mod='default', down_action='pass-through',
                       tun_pri=None):
        self.step.genInfo("Add route policy")
        nepk_id = self.getNepkId(sp)
        cur_maps = getGmsRestSession(GmsRestURL.GMS_ROUTE_POLICY_GET % nepk_id)
        new_rule = copy.deepcopy(cur_maps['data']['map1']['prio']['65535'])
        new_rule['set']['0']['auto_mod'] = '{}'.format(auto_mod)
        new_rule['set']['0']['auto_overlay'] = 0
        new_rule['set']['0']['auto_ena'] = False
        new_rule['set']['0']['passthru_ena'] = False
        new_rule['set']['0']['passthru_shape_ena'] = True
        new_rule['set']['0']['drop_ena'] = False
        new_rule['set']['0']['down_action'] = '{}'.format(down_action)
        new_rule['set']['0']['tun_pri'] = '{}'.format(tun_pri)
        new_rule['self'] = priority
        new_rule['gms_marked'] = False
        new_rule['match']['0']['acl'] = ""  # '{}'.format(acl_name)
        new_rule['comment'] = 'Added by packet flow automation'
        cur_maps['data']['map1']['prio'].update({'{}'.format(priority): new_rule})
        # appliancePostBySp(RestURL.ROUTE_MAPS, cur_maps, sp)
        resp = postGmsRestSession(GmsRestURL.GMS_ROUTE_POLICY_POST % nepk_id, cur_maps)
        self.step.genInfo("Added route-map")
        time.sleep(10)
        return resp

    def deleteRoutePolicy(self, sp, priority):
        self.step.genInfo("Delete route policy")
        nepk_id = self.getNepkId(sp)
        cur_maps = getGmsRestSession(GmsRestURL.GMS_ROUTE_POLICY_GET % nepk_id)
        cur_maps['data']['map1']['prio'].pop('{}'.format(priority))
        resp = postGmsRestSession(GmsRestURL.GMS_ROUTE_POLICY_POST % nepk_id, cur_maps)
        self.step.genInfo("Deleted route policy")
        time.sleep(10)
        return resp

    def addSubnet(self, sp, subnet, nexthop=None, metric=None, segment=None):
        cmd = "subnet {}".format(subnet)
        if nexthop:
            cmd += " nexthop {}".format(nexthop)
        if metric:
            cmd += " metric {}".format(metric)
        if segment:
            cmd += " segment {}".format(segment)
        sp.execute(cmd)

    def delSubnet(self, sp, subnet, nexthop=None, metric=None, segment=None):
        cmd = "no subnet {}".format(subnet)
        if nexthop:
            cmd += " nexthop {}".format(nexthop)
        if metric:
            cmd += " metric {}".format(metric)
        if segment:
            cmd += " segment {}".format(segment)
        sp.execute(cmd)

    def configCryptoVR(self, vr_session, local_ip, remote_ip, key, isakmp_profile):
        self.step.genStep("Configuring Crypto for ipsec tunnel on VR")
        cmd_list = ['conf t',
                    'crypto isakmp policy 1',
                    "encr aes",
                    "authentication pre-share",
                    "group 2",
                    "lifetime 21600",
                    "crypto isakmp key " + key + " address " + remote_ip,
                    "crypto isakmp keepalive 10 10 periodic",
                    "crypto isakmp profile " + isakmp_profile,
                    "keyring default",
                    "self-identity address",
                    "match identity address " + remote_ip + (" 255.255.255.255"),
                    "crypto ipsec transform-set strong esp-aes esp-md5-hmac",
                    "mode tunnel",
                    "crypto ipsec transform-set strong1 esp-aes esp-sha-hmac",
                    "mode tunnel",
                    "crypto ipsec profile VTI",
                    "set security-association lifetime seconds 21600",
                    "set transform-set strong strong1",
                    "set isakmp-profile " + isakmp_profile,
                    "responder-only",
                    "end"]
        self.configVR(vr_session, cmd_list=cmd_list)

    def delete_crypto_VR(self, vr_session, remote_ip, key, isakmp_profile=""):
        '''
        This method is used to delete crypto configs on VR
        :param vr_session:
        :param remote_ip:
        :param key:
        :param isakmp_profile:
        :return:
        '''
        self.step.genStep("Deleting crypto for ipsec tunnel on VR")
        cmd_list = ["conf t",
                    "no crypto isakmp policy 1",
                    "no crypto isakmp key " + key + " address " + remote_ip,
                    "no crypto isakmp keepalive",
                    "no crypto ipsec profile VTI",
                    "no crypto isakmp profile " + isakmp_profile,
                    "no crypto ipsec transform-set strong",
                    "no crypto ipsec transform-set strong1",
                    "no crypto isakmp profile " + isakmp_profile,
                    "end"]
        for x in cmd_list:
            self.step.genInfo(x)
            vr_session.execute(x)
            time.sleep(3)

    def configVR(self, vrsess, cmd_list=""):
        self.step.genInfo("Configuring VR")
        # list(map(lambda x: vrsess.execute(x), cmd_list))
        for cmd in cmd_list:
            self.step.genInfo(cmd)
            vrsess.execute(cmd)

    def configIpsecTunnelVR(self, vr_session, tunnel_name, tunnel_ip, local_ip, remote_ip, ipsec_profile=None):
        self.step.genStep("Configuring {} tunnel on VR".format(tunnel_name))
        if ipsec_profile == None:
            ipsec_profile = "VTI"
        cmd_list1 = ["conf t",
                     "no interface " + tunnel_name]
        self.configVR(vr_session, cmd_list1)

        time.sleep(3)

        cmd_list = ["conf t",
                    "interface " + tunnel_name,
                    "ip address " + tunnel_ip + (" 255.255.255.0"),
                    "tunnel source " + local_ip,
                    "tunnel mode ipsec ipv4",
                    "tunnel destination " + remote_ip,
                    "tunnel protection ipsec profile {}".format(ipsec_profile),
                    "end"]
        self.configVR(vr_session, cmd_list)

    def verifyIpsecTunnelUp(self, spsession, tunnel="bgp_ipsec", tunnel_up_check=True):
        output = ""
        for i in range(30):
            output = spsession.execute("show tunnel %s" % tunnel)
            if "Up - Active" in output:
                break
            else:
                time.sleep(10)
        if tunnel_up_check:
            assert_true("Up - Active" in output, "Ipsec tunnel is not up")
        else:
            assert_false("Up - Active" in output, "Ipsec tunnel is still up")

    def delete_ipsec_tunnel_VR(self, vr_session, tunnel_name):
        """
        This method is used to remove ipsec tunnel in VR
        :param vr_session:
        :param tunnel_name:
        :return:
        """
        self.step.genStep("Delete ipsec tunnel {} on VR".format(tunnel_name))
        cmd_list1 = ["conf t",
                     "no interface " + tunnel_name,
                     "end"]
        self.configVR(vr_session, cmd_list1)

    def createIpsecTunnelCLI(self, spsession, tunnel_name="", s_ip="", d_ip="", key=""):
        self.step.genStep("Configuring {} on appliance".format(tunnel_name))
        for i in range(10):
            output = spsession.execute("interface tunnel %s create %s %s 100 auto ipsec_ip" % (tunnel_name, s_ip, d_ip))
            if "exists" in output:
                self.step.genInfo("Remove not completed, try again")
                spsession.execute("no interface tunnel %s" % tunnel_name)
                time.sleep(15)
            else:
                break
        spsession.execute("interface tunnel %s ipsec preshared-key %s" % (tunnel_name, key))
        spsession.execute("interface tunnel %s ipsec ike-version 1" % tunnel_name)
        spsession.execute("interface tunnel %s ipsec ike-id-local %s" % (tunnel_name, s_ip))
        spsession.execute("interface tunnel %s admin up" % tunnel_name)
        spsession.execute("wr m")

    def deleteIpsecTunnelCLI(self, spsession, tunnel_name=""):
        self.step.genInfo("Remove not completed, try again")
        spsession.execute("no interface tunnel %s" % tunnel_name)
        spsession.execute("wr m")

    def createVTIInterfaceCLI(self, spsession, local_ip="", ipsec_tunnel="", vti_interface="", interface_type="wan",
                              vrf_name="Default", zone_name="Default"):
        self.step.genStep("Configuring VTI interface {} on appliance".format(vti_interface))
        vrf_id = self.get_segment_id(vrf_name)
        zone_id = self.get_zone_id_vrf(vrf_name, zone_name)
        self.step.genInfo("Zone Id of VRf Name %s is %d" % (vrf_name, zone_id))
        # interface vti0 virtual vti ipaddress <redacted-ip> netmask 255.255.255.0 tunnel VR2_IPSEC2
        spsession.execute("no interface %s virtual vti" % (vti_interface))
        time.sleep(10)
        spsession.execute(("interface %s virtual vti ipaddress %s netmask 255.255.255.0 tunnel %s") % (
        vti_interface, local_ip, ipsec_tunnel))
        spsession.execute(
            "internal set modify - /net/if2/config/virtual/vti/%s/vrf_id value uint16 %d" % (vti_interface, vrf_id))
        spsession.execute(
            "internal set modify - /net/if2/config/virtual/vti/%s/zone value uint16 %d" % (vti_interface, int(zone_id)))
        spsession.execute("internal set modify - /net/if2/config/virtual/vti/%s/side value string %s" % (
        vti_interface, interface_type))
        spsession.execute("wr m")
        time.sleep(15)

    def verifyVTIInterface(self, spsession, vti_interface="", ip_address=""):
        self.step.genStep("Verifying vti interface {} on appliance".format(vti_interface))
        actual_got = 0
        for i in range(5):
            output = spsession.execute("sh interfaces %s" % vti_interface)
            lines = output.splitlines()
            actual_got = 0
            for line in lines:
                if ('ip address' in line.lower() or 'ipv4 address' in line.lower()) and ip_address in line.lower():
                    actual_got = actual_got + 1
                if 'link up' in line.lower() and "yes" in line.lower():
                    actual_got = actual_got + 1
            if actual_got == 2:
                break
            else:
                time.sleep(3)
        assert_true(actual_got == 2)

    def deleteVTIInterfaceCLI(self, spsession, vti_interface=""):
        self.step.genStep('Delete vti interface {} on appliance through CLI'.format(vti_interface))
        spsession.execute("interface %s shutdown" % vti_interface)
        spsession.execute("no interface %s virtual vti" % vti_interface)

    def createVTI(self, sp=None, vtidata=None, vti_name=None, tunnel_name=None, vti_ip=None, mask=None, side="wan",
                  vrf=0, zone_id=0, label=""):
        self.step.genStep('Create vti interface {} on appliance'.format(vti_name))
        if sp is None:
            sp = self.sp
        if tunnel_name is None:
            tunnel_name = self.ipsla_thirdparty_tunnel
        if vti_ip is None:
            vti_ip = self.vti_ip
        if mask is None:
            mask = self.vti_mask
        vrf_id = vrf
        if vrf != 0:
            vrf_id = self.get_segment_id(segment=vrf)
        if vtidata is None:
            vtidata = {
                vti_name: {
                    "ipaddr": vti_ip,
                    "nmask": mask,
                    "tunnel": tunnel_name,
                    "side": side,
                    "label": label,
                    "zone": zone_id,
                    "vrf_id": vrf_id,
                    "gms_marked": "false"
                }
            }
        appliancePostBySp(RestURL.VTI, vtidata, sp)

    def deleteVTI(self, sp=None, vti_name=None):
        if sp is None:
            sp = self.sp
        if vti_name is None:
            vti_name = self.vti
        vti_data = applianceGetBySp(RestURL.VTI, sp)
        if vti_data:
            tail_url = RestURL.VTI + "/" + vti_name
            applianceRestDeleteBySp(tail_url, sp)

    def addSubnets(self, sp=None, subnet=('0.0.0.0/0'), data=None, metric=40):
        self.step.genStep("Add subnet under route page")
        if sp is None:
            assert_false(False, "Pls provide the sp details")
        if data is None:
            data = {"prefix": {subnet: {
                "nhop": {self.internet_ip: {"interface": {self.dep_interfaces[1]: {"dir": "ANY", "metric": metric}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, data, sp)
        time.sleep(5)
        routeTable = applianceGetBySp(RestURL.SUBNETS3_CONFIGURED, sp)
        self.step.genInfo(routeTable)

    def delSubnets(self, sp, subnets=None, data=[]):
        self.step.genStep("Delete subnet under route page")
        if not data:
            if subnets is None:
                if self.beyond9000:
                    data = [('no subnet 0.0.0.0/0 segment Default nexthop %s interface %s') % (
                    self.internet_ip, self.dep_interfaces[1])]
                else:
                    data = [('no subnet 0.0.0.0/0 nexthop %s interface %s') % (self.internet_ip, self.dep_interfaces[1])]
        list(map(lambda x: sp.execute(x), data))

    def applyOverlayWithHub(self, sps, bio, hub_nepk):
        self.step.genStep("Apply BIO with Hub configuration on appliances")
        if sps is None:
            sps = self.sps
        # remove hub and apply mesh
        self.step.genStep("Restore all appliances to Role Mesh.")
        list(map(lambda id: postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % id,
                                               {"id": id, "networkRole": 0}), self.nepks))
        # set hub
        self.step.genStep("Set appliance %s to Role Hub." % hub_nepk)
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % hub_nepk, {"id": hub_nepk, "networkRole": 1})
        time.sleep(30)
        overlays = self.gmsrest.getOverlays()
        ol_id = str([x for x in overlays if x['name'] == bio][0]['id'])
        appliance_ids = []
        for sp in sps:
            appliance_ids.append(str(self.getApplianceID(sp['name'])))
        self.gmsrest.addApplyOverlays(nepk=appliance_ids, overlayid=ol_id)
        time.sleep(60)

    def add_ipf_rule(self, sp=None, ipf_data=None, src_subnet=("0.0.0.0/0"), dst_subnet=("0.0.0.0/0"), dst_port="",
                     protocol="", target_ip="", target_port="", src_int="", vrf="Default"):
        self.step.genStep("Adding new IPF rules to the appliance for destination vrf %s" % vrf)
        if sp is None:
            sp = self.sps[0]
        if ipf_data is None:
            seg_id = self.get_segment_id(segment=vrf)
            ipf_data = [
                {
                    "srcSubnet": src_subnet,
                    "destSubnet": dst_subnet,
                    "destPort": dst_port,
                    "protocol": protocol,
                    "targetIp": target_ip,
                    "targetPort": target_port,
                    "comment": "Automation IPF",
                    "srcIf": src_int,
                    "vrf_id": seg_id
                }
            ]
        appliancePostBySp(RestURL.VRF_INBOUND_PORT_FORWARDING, ipf_data, sp)
        self.step.genInfo("New IPF rules added to the appliance")

    def del_ipf_rule(self, sp=None):
        self.step.genStep("Delete IPF rules from the appliance")
        if sp is None:
            sp = self.sps[0]
        ipf_data = []
        appliancePostBySp(RestURL.VRF_INBOUND_PORT_FORWARDING, ipf_data, sp)
        self.step.genInfo("IPF rules deleted from the appliance")

    def configVRDisablePaging(self, vrsess):
        self.step.genStep("VR paging disable, setting VR terminal length to 0")
        vrsess.execute("terminal length 0")

    def config_Loopback_VR(self, vrsession, loopback_ip=(lab_credentials.get('ip_2468'))):
        self.step.genStep("Configure loopback interface and ip({}) on VR".format(loopback_ip))
        # interface Loopback0
        # ip address <redacted-ip> 255.255.255.0
        loopback_cli = ["conf t", "interface Loopback0", ("ip address %s 255.255.255.0") % loopback_ip, "end"]
        for x in loopback_cli:
            self.step.genInfo(x)
            vrsession.execute(x)

    def unconfig_Loopback_VR(self, vrsession, loobback="Loopback0"):
        self.step.genStep("Unconfigure loopback interface on VR")
        loopback_cli = ["conf t", "no interface " + loobback, "end"]
        for x in loopback_cli:
            self.step.genInfo(x)
            vrsession.execute(x)

    def configBGPVR(self, session, neighbor=None, asn=100, remote_asn=100, via_loopback=True, from_interface="",
                    append=False):
        self.step.genStep("configure BGP on VR, neighbor({}), local asn({}), remote asn({}), loopback({})".format(
            neighbor, asn, remote_asn, via_loopback))
        if not append:
            output = session.execute("show running-config | sec bgp")
            remove_bgp_cmd = ""
            if "router bgp" in output:
                lines = output.splitlines()
                for line in lines:
                    if "router bgp" in line:
                        remove_bgp_cmd = "no %s" % line
                        break

            session.execute("configure terminal")
            if remove_bgp_cmd != "":
                session.execute(remove_bgp_cmd)

        session.execute("configure terminal")
        session.execute("router bgp %d" % asn)
        session.execute("bgp log-neighbor-changes")
        session.execute("redistribute connected")
        # session.execute("redistribute static")
        session.execute("neighbor %s remote-as %d" % (neighbor, remote_asn))
        # if asn != remote_asn:
        #     session.execute("neighbor %s ebgp-multihop 3" % neighbor)
        if via_loopback:
            session.execute("neighbor %s update-source loopback 0" % neighbor)  # use loopback to reach neighbor
        elif from_interface != "":
            session.execute("neighbor %s update-source %s" % (neighbor, from_interface))
        session.execute("end")

    def configVRRoute(self, session, routes=[]):
        self.step.genStep("Configure routes on VR")
        session.execute("configure terminal")
        for route in routes:
            session.execute(route)  # add route to loopback of appliance
        session.execute("end")

    def configBGPAppliance(self, session, router_id=(lab_credentials.get('ip_0013')), neighbor=None, asn=0, remote_asn=50,
                           vti_interface="vti0", adjacency="single-hop"):
        self.step.genStep("Configure bgp on appliance, router_id({}), neighbor({}), asn({}), remote_asn({}), "
                          "vti_interface({})".format(router_id, neighbor, asn, remote_asn, vti_interface))
        session.execute("bgp asn %d" % asn)
        # if self.beyond8200:
        session.execute("bgp neighbor %s local-interface %s" % (neighbor, vti_interface))
        # if self.beyond8210:
        session.execute("bgp neighbor %s remote-as %d" % (neighbor, remote_asn))
        # self.configRouting821(session)
        session.execute("bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound" % neighbor)
        session.execute("bgp neighbor %s route-map default_rtmap_bgp_outbound_pe outbound" % neighbor)
        # else:
        #     session.execute("bgp neighbor %s remote-as %d branch" % (neighbor, remote_asn))
        # if adjacency == "multi-hop":
        #     session.execute("no bgp neighbor %s single-hop" % neighbor)
        # else:
        session.execute("bgp neighbor %s single-hop" % neighbor)
        session.execute("bgp router-id %s" % router_id)
        session.execute("wr m", timeout=50)
        session.execute("bgp enable", timeout=50)

    def unconfigBGPVR(self, session, asn=0):
        self.step.genStep("Unconfigure BGP on VR")
        """
        no router bgp 20
        """
        session.execute("configure terminal")
        session.execute("no router bgp %d" % asn)
        session.execute("end")

    def unconfigBGPAppliance(self, session, nbr=""):
        self.step.genStep("Unconfigure bgp on appliance, neighbor({})".format(nbr))
        session.execute("show bgp neighbors")
        if nbr == "":
            session.execute(("no bgp neighbor " + lab_credentials.get('ip_3036')))
        else:
            session.execute("no bgp neighbor %s" % nbr)

        session.execute("bgp disable", timeout=50)
        session.execute("wr m", timeout=50)

    def verifyBgpSession(self, sp_session, vti_ip, status="Established"):
        self.step.genStep("Verify bgp session on appliance, ip({}), status({})".format(vti_ip, status))
        for i in range(60):
            output = sp_session.execute("show bgp neighbors")
            if status in output:
                break
            else:
                time.sleep(5)
        assert_true(vti_ip in output and status in output)

    # "=================================================================="
    # Added by Mayur
    # "=================================================================="
    def configBgpOnSp(self, sp_bgp_conf_data):
        """
        Configures the BGP on the Ecorg appliance.
        :param sp_bgp_conf_data:
        e.g: self.sp_bgp_conf_data = [{'segment': self.default_segment,
                                      'sp': self.sp_b,
                                      'rtr_id': self.default_segment_rtr_id,
                                      'peers_cnt': 5,
                                      'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[0]: 2,
                                                                 self.ecvb_lan0_vlan_ids[6]: 3},
                                      'sp_asn': self.sp_bgp_asn,
                                      'peer_asn': self.spirent_bgp_asn},
                                     {'segment': self.red_segment,
                                      'sp': self.sp_b,
                                      'rtr_id': self.red_segment_rtr_id,
                                      'peers_cnt': 2,
                                      'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[1]: 2},
                                      'sp_asn': self.sp_bgp_asn,
                                      'peer_asn': self.spirent_bgp_asn}]

        :return:
        """
        for conf_data in sp_bgp_conf_data:
            sp = conf_data['sp']
            segment = conf_data['segment']
            sp_asn = conf_data['sp_asn'] if 'sp_asn' in conf_data else 100
            peer_asn = conf_data['peer_asn'] if 'peer_asn' in conf_data else 200
            rtr_id = conf_data['rtr_id']
            # peer_ips = self.preparePeerIps(conf_data['no_of_peers_on_vlan_id'])
            # conf_data['peer_ips'] = peer_ips
            # conf_data['peer_ips'] = conf_data['peer_ip']
            self.step.genStep('Configuring BGP on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data = {
                "asn": sp_asn,
                "enable": True,
                "enable_gms_marked": False,
                "graceful_restart_en": False,
                "log_nbr_msgs": True,
                "max_restart_time": 120,
                "remote_as_path_advertise": False,
                "rtr_id": rtr_id,
                "stale_path_time": 150}
            segment_id = self.get_segment_id(segment)
            appliancePostBySp(RestURL.VRF_BGP_CONFIG % segment_id, rest_data, sp)

    def addBgpPeersOnSp(self, sp, segment='Default', peer_ips=None, local_interface='any', peer_asn="200",
                        peer_type='Branch', enable=True, next_hop_self=False, keep_alive_timer=30, hold_timer=90,
                        md5_passwd='', export_map=4294967295, gms_marked=False, import_rtes=True, in_med=0,
                        directly_connected=True, bfd=False):
        """
        Adds the BGP peers on the given Ecorg appliance and on the given segment.
        :param sp:
        :param segment:
        :param peer_ips: list of peer ips
        :param local_interface:
        :param peer_asn:
        :param peer_type:
        :param enable:
        :param next_hop_self:
        :param keep_alive_timer:
        :param hold_timer:
        :param md5_passwd:

        :param export_map:
        :param gms_marked:
        :param import_rtes:
        :param in_med:
        :param directly_connected:
        :param bfd
        :return:
        """
        self.step.genStep(
            'Adding BGP peers %s on the %s segment on the appliance %s.' % (peer_ips, segment, sp['name']))
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, sp)
        for peer_ip in peer_ips:
            if self.config_custom_bgp_rtmaps:
                rtmap_inbound = self.custom_bgp_inbound_rtmaps[self.curr_bgp_peers_cnt]
                rtmap_outbound = self.custom_bgp_outbound_rtmaps[self.curr_bgp_peers_cnt]
            elif self.config_mix_of_default_and_custom_bgp_rtmaps:
                rtmap_inbound = self.default_bgp_inbound_rtmap if (self.curr_bgp_peers_cnt % 2) else \
                    self.custom_bgp_inbound_rtmaps[self.curr_bgp_peers_cnt]
                rtmap_outbound = self.default_bgp_outbound_rtmap if (self.curr_bgp_peers_cnt % 2) else \
                    self.custom_bgp_outbound_rtmaps[self.curr_bgp_peers_cnt]
            else:
                rtmap_inbound = self.default_bgp_inbound_rtmap
                rtmap_outbound = self.default_bgp_outbound_rtmap
            new_peer_data = {
                "self": peer_ip,
                "remote_as": peer_asn,
                "type": peer_type,
                "next_hop_self": next_hop_self,
                "store_received_routes": False,
                "as_override": False,
                "password": "",
                "enable": enable,
                "ka": keep_alive_timer,
                "hold": hold_timer,
                "lcl_interface": local_interface,
                "rtmap_inbound": rtmap_inbound,
                "rtmap_outbound": rtmap_outbound,
                "bfd_desired": bfd,
                "directly_connected": directly_connected
            }
            if self.beyond9400:
                new_peer_data["evpn"] = False
            self.curr_bgp_peers_cnt += 1
            rest_data[peer_ip] = new_peer_data
        appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, rest_data, sp)

    def removeBgpOnSp(self, sp_bgp_conf_data):
        """
        Removes BGP peers and then disables BGP on Ecorg appliance.
        :param sp_bgp_conf_data:
                we can use same data used for the method configBgpOnSp
        :return:
        """
        if sp_bgp_conf_data:
            for conf_data in sp_bgp_conf_data:
                sp = conf_data['sp']
                segment = conf_data['segment']
                self.step.genStep('Disabling BGP on the %s segment on the appliance %s.' % (segment, sp['name']))
                segment_id = str(self.get_segment_id(segment))
                self.deleteBgpPeersOnSp(sp, segment)
                bgp_rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG % segment_id, sp)
                bgp_rest_data['enable'] = False
                appliancePostBySp(RestURL.VRF_BGP_CONFIG % segment_id, bgp_rest_data, sp)

    def deleteBgpPeersOnSp(self, sp, segment='Default', peers=None):
        """
        Deletes the BGP peers on the ecorg appliance.
        :param sp:
        :param segment:
        :param peers: list of peers to be deleted, no peers parameter is not passed, it deletes all the peers.

        :return:
        """
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, sp)
        if peers:
            self.step.genStep(
                'Deleting the BGP peers %s on the %s segment on the appliance %s.' % (peers, segment, sp['name']))
            for peer in peers:
                rest_data.pop(peer, None)
        else:
            self.step.genStep(
                'Deleting all the BGP peers on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data = {}
        appliancePostBySp(RestURL.VRF_BGP_CONFIG_NEIGHBOR % segment_id, rest_data, sp)

    def verifyBgpPeersStateOnSp(self, bgp_state='Established', time_out=120):
        """
        Verifies the BGP Peers state on the ecorg appliance & on the segment based on self.sp_bgp_conf_data.
        :param time_out:
        :return:
        """
        peers_state = False
        t = 0
        loop = 1
        valid_idle_states = {'Idle', 'Connect', 'Active'}
        while t < time_out:
            total_peers = 0
            act_result = []
            self.step.genStep('Verifying BGP Peers state: loop %s' % loop)
            for conf_data in self.sp_bgp_conf_data:
                sp = conf_data['sp']
                segment = conf_data['segment']
                total_peers += int(conf_data['peers_cnt'])
                act_result.extend(self.getBgpPeersStateOnSp(sp, segment))
            if bgp_state == 'Idle':
                # All states must be in valid_idle_states
                if total_peers == len(act_result) and all(state in valid_idle_states for state in act_result):
                    peers_state = True
                    break
            else:
                if total_peers == len(act_result) and set([bgp_state]) == set(act_result):
                    peers_state = True
                    break
            time.sleep(10)
            t += 10
            loop += 1
        self.step.genInfo('Neighbors state: %s' % act_result)
        assert_true(peers_state, 'BGP peers state is not as expected on the appliance.')

    def getBgpPeersStateOnSp(self, sp, segment='Default', peer_ips=None):
        """
        Gets the BGP peers state on the given ecorg appliance & on the given segment.
        :param sp:
        :param segment:
        :param peer_ips: list of peer ips to get the state, if this parameter is not passed, it will get the state of all the peers.

        :return peers_state:
        """
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_BGP_STATE % segment_id, sp)
        peers_state = []
        if 'neighbor' in list(rest_data.keys()):
            if peer_ips:
                self.step.genStep('Get the BGP peer "%s" state on the %s segment on the appliance %s.' % (
                peer_ips, segment, sp['name']))
                peers = [x for x in rest_data['neighbor']['neighborState'] if x['peer_ip'] in peer_ips]
            else:
                self.step.genStep(
                    'Get all the BGP peers state on the %s segment on the appliance %s.' % (segment, sp['name']))
                peers = [x for x in rest_data['neighbor']['neighborState']]
            peers_state = [x['peer_state_str'] for x in peers]
        return peers_state

    def down_interface(self, sp, interface):
        cmd = "interface %s shutdown" % interface
        self.spsession[sp['name']].execute(cmd)

    def up_interface(self, sp, interface):
        cmd = "no interface %s shutdown" % interface
        self.spsession[sp['name']].execute(cmd)

    def getInterfaceStatus(self, sp, interface):
        resp = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp)
        interfaces_info = resp['ifInfo']
        for interface_info in interfaces_info:
            if interface_info['ifname'] == interface:
                return interface_info['oper']
        return False

    # def configBgpOnVr(self, vr_session, vr_asn, peer_ip, peer_asn, from_interface, via_loopback=True, vr_config=[]):
    #     self.step.genStep("Configure BGP on VR")

    def configBgpOnVr(self, vrsession, rtr_id="", neighbor="", asn=100, remote_asn=100, networks=None,
                      ebgp_multihop=False, redist_connected=False, redist_static=False, redist_ospf=False,
                      from_interface="lo0", send_comm=False, comm_type="both", rtmap=False, rtmap_dir="out", bfd=False):
        if networks is None:
            networks = []
        output = vrsession.execute("show running-config | sec bgp")
        remove_bgp_cmd = ""
        if "router bgp" in output:
            lines = output.splitlines()
            for line in lines:
                if "router bgp" in line:
                    remove_bgp_cmd = "no {}".format(line)
                    break
        vrsession.execute("configure terminal")
        if remove_bgp_cmd != "":
            vrsession.execute(remove_bgp_cmd)
        vrsession.execute("router bgp {}".format(asn))
        vrsession.execute("bgp router-id {}".format(rtr_id))
        vrsession.execute("bgp log-neighbor-changes")
        if redist_connected:
            vrsession.execute("redistribute connected")
        if redist_static:
            vrsession.execute("redistribute static")
        if redist_ospf:
            vrsession.execute("redistribute ospf")
        vrsession.execute("neighbor {} remote-as {}".format(neighbor, remote_asn))
        if ebgp_multihop:
            if asn != remote_asn:
                vrsession.execute("neighbor {} ebgp-multihop 3".format(neighbor))
        vrsession.execute("neighbor {} update-source {}".format(neighbor, from_interface))
        for nw in networks:
            vrsession.execute("network {} mask {}".format(nw[0], nw[1]))
        if send_comm:
            vrsession.execute("neighbor {} send-community {}".format(neighbor, comm_type))
        if rtmap:
            vrsession.execute("neighbor {} route-map {} {}".format(neighbor, rtmap, rtmap_dir))
        if bfd:
            vrsession.execute("neighbor {} fall-over bfd".format(neighbor))
        vrsession.execute("end")

    def configBfdOverBgpOnVr(self, vrsession, neighbor="", asn=200):
        cmd_list = ['conf t',
                    'router bgp {}'.format(asn),
                    'neighbor {} fall-over bfd'.format(neighbor),
                    'end']
        for cmd in cmd_list:
            vrsession.execute(cmd)

    def deleteBgpOnVr(self, vr_session, vr_asn, vr_config=[]):
        self.step.genStep("Delete BGP on VR")
        if not vr_config:
            vr_config = ["conf t",
                         "no router bgp {}".format(vr_asn),
                         "end"]
        self.execute_vr_cmd(vr_session, vr_config)

    def execute_vr_cmd(self, vr_session, vr_config):
        for cmd in vr_config:
            self.step.genInfo(cmd)
            vr_session.execute(cmd)

    def configCryptoVR(self, vr_session, local_ip, remote_ip, key, isakmp_profile):
        self.step.genStep("Configuring Crypto for ipsec tunnel on VR")
        cmd_list = ['conf t',
                    'crypto isakmp policy 1',
                    "encr aes",
                    "authentication pre-share",
                    "group 2",
                    "lifetime 21600",
                    "crypto isakmp key " + key + " address " + remote_ip,
                    "crypto isakmp keepalive 10 10 periodic",
                    "crypto isakmp profile " + isakmp_profile,
                    "keyring default",
                    "self-identity address",
                    "match identity address " + remote_ip + (" 255.255.255.255"),
                    "crypto ipsec transform-set strong esp-aes esp-md5-hmac",
                    "mode tunnel",
                    "crypto ipsec transform-set strong1 esp-aes esp-sha-hmac",
                    "mode tunnel",
                    "crypto ipsec profile VTI",
                    "set security-association lifetime seconds 21600",
                    "set transform-set strong strong1",
                    "set isakmp-profile " + isakmp_profile,
                    "responder-only",
                    "end"]
        self.configVR(vr_session, cmd_list=cmd_list)

    def config_crypto_IKEv2_VR(self, vr_session=None, peer_name=None, remote_ip=None, key=None, ipsec_profile=None):
        '''
        This method is used to configure IKEv2/IPsec on VR
        :param vr_session:
        :param peer_name:
        :param remote_ip:
        :param key:
        :return:
        '''

        cmd_list = ['conf t',
                    'ip access-list extended SITE1-SITE2-CACL',
                    "permit ip any any",
                    "crypto ikev2 proposal PROP-SITE2",
                    "encryption aes-cbc-256",
                    "integrity sha512",
                    "group 14",
                    "crypto ikev2 policy POL-SITE2",
                    "proposal PROP-SITE2",
                    "crypto ikev2 keyring KR-1",
                    "peer " + peer_name,
                    "address " + remote_ip,
                    "pre-shared-key " + key,
                    "crypto ikev2 profile SITE2-PROFILE",
                    "match identity remote address " + remote_ip + (" 255.255.255.255"),
                    "authentication local pre-share",
                    "authentication remote pre-share",
                    "keyring local KR-1",
                    "crypto ipsec transform-set SITE2-TS esp-aes esp-sha384-hmac",
                    "mode tunnel",
                    "crypto ipsec profile " + ipsec_profile,
                    "set transform-set SITE2-TS",
                    "set pfs group14",
                    "set ikev2-profile SITE2-PROFILE",
                    "responder-only",
                    "crypto map CMAP-SITE2 10 ipsec-isakmp",
                    "set peer " + remote_ip,
                    "set transform-set SITE2-TS",
                    "set pfs group14",
                    "set ikev2-profile SITE2-PROFILE",
                    "match address SITE1-SITE2-CACL",
                    "end"]
        self.configVR(vr_session, cmd_list=cmd_list)

    def delete_crypto_VR_v2(self, vr_session, ipsec_profile):
        '''
        This method is used to delete IKEv2 crypto configs on VR
        :param vr_session:
        :param ipsec_profile:
        :return:
        '''

        cmd_list = ['conf t',
                    'no ip access-list extended SITE1-SITE2-CACL',
                    "no crypto map CMAP-SITE2 10 ipsec-isakmp",
                    "no crypto ipsec profile " + ipsec_profile,
                    'no crypto ipsec transform-set SITE2-TS',
                    "no crypto ikev2 profile SITE2-PROFILE",
                    "no crypto ikev2 keyring KR-1",
                    "no crypto ikev2 policy POL-SITE2",
                    "no crypto ikev2 proposal PROP-SITE2",
                    "end"]
        self.configVR(vr_session, cmd_list=cmd_list)

    def create_ikev2_ipsec_tunnel_cli(self, spsession, tunnel_name="", s_ip="", d_ip="", key="", ike_rekey_timer=30,
                                      ipsec_lifebytes=0, ipsec_rekey_timer=30, enable_state="enable", pfs_group=14,
                                      dh_group=14):
        for i in range(10):
            output = spsession.execute("interface tunnel %s create %s %s 100 auto ipsec_ip" % (tunnel_name, s_ip, d_ip))
            if "exists" in output:
                self.step.genInfo("Remove not completed, try again")
                spsession.execute("no interface tunnel %s" % tunnel_name)
                time.sleep(15)
            else:
                break
        spsession.execute("interface tunnel %s ipsec preshared-key %s" % (tunnel_name, key))
        spsession.execute("interface tunnel {0} alias {0}".format(tunnel_name))
        spsession.execute("interface tunnel %s ipsec ike-version 2" % tunnel_name)
        spsession.execute("interface tunnel {} ipsec ike-lifetime {}".format(tunnel_name, ike_rekey_timer))
        spsession.execute("interface tunnel %s ipsec ike-id-local %s" % (tunnel_name, s_ip))
        spsession.execute("interface tunnel {} ipsec ike-id-remote {}".format(tunnel_name, d_ip))
        spsession.execute("interface tunnel {} ipsec ike-auth-algo sha512".format(tunnel_name))
        spsession.execute("interface tunnel {} ipsec ike-crypto-algo aes256".format(tunnel_name))
        spsession.execute("interface tunnel {} ipsec auth-algorithm sha384".format(tunnel_name))
        spsession.execute("interface tunnel {} ipsec crypto-algorithm default".format(tunnel_name))
        spsession.execute("interface tunnel {} ipsec lifebyte {}".format(tunnel_name, ipsec_lifebytes))
        spsession.execute("interface tunnel {} ipsec lifetime {}".format(tunnel_name, ipsec_rekey_timer))
        spsession.execute("interface tunnel {} ipsec pfs {}".format(tunnel_name, enable_state))
        spsession.execute("interface tunnel {} ipsec pfsgroup {}".format(tunnel_name, pfs_group))
        spsession.execute("interface tunnel {} ipsec dhgroup {}".format(tunnel_name, dh_group))
        spsession.execute("interface tunnel %s admin up" % tunnel_name)
        spsession.execute("wr m")

    def get_tunnel_id_using_alias(self, sp=None, tunnel_name=None):
        '''
        This method returns the tunnel ID using tunnel alias
        :param sp:
        :param tunnel_name:
        :return:
        '''
        if sp == None:
            sp = self.sp1
        if tunnel_name == None:
            tunnel_name = self.ipsec_ecva
        self.step.genStep("Get passthrough tunnels data from which 3rd party IKE/IPSec parameters to be configured")
        passthrough_tunnels_data = applianceGetBySp(RestURL.THIRD_PARTY_TUNNELS_CONFIG, sp)
        for k, v in passthrough_tunnels_data.items():
            if v['alias'] == tunnel_name:
                return k

    def delete_3rd_party_tunnel(self, sp=None, tunnel_id=None):
        if sp == None:
            sp = self.sp1
        if tunnel_id is not None:
            tail_url = RestURL.THIRD_PARTY_TUNNELS_CONFIG + "/" + tunnel_id
            applianceRestDeleteBySp(tail_url, sp)
            self.step.genStep("Wait for 15 sec until 3rd party tunnels are removed")
            time.sleep(15)
        else:
            self.step.genStep("Tunnel ID can't be none")

    def configOspfOnVr(self, vr_session, vr_router_id, network, vr_config=[]):
        self.step.genStep(" Config ospf on VR2 and check ospf establish. ")
        if not vr_config:
            vr_config = [
                "config t",
                "router ospf 100",
                "router-id %s" % vr_router_id,
                ("network %s 0.0.0.255 area 0.0.0.0") % network,
                "exit",
                "exit"
            ]
        self.execute_vr_cmd(vr_session, vr_config)

    def deleteOspfOnVr(self, vr_session, ospf_id=1, vr_config=[]):
        vr_config = ['config t', 'no router ospf {}'.format(ospf_id), 'end']
        self.execute_vr_cmd(vr_session, vr_config)

    def configOspfOnSp(self, sp_ospf_conf_data):
        """
        Configures the OSPF on the Ecorg appliance.
        :param sp_ospf_conf_data:
        e.g: self.sp_ospf_conf_data = [{'segment': self.default_segment,
                                       'sp': self.sp_b,
                                       'rtr_id': self.default_segment_rtr_id,
                                       'area': self.ospf_area,
                                       'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[0]),
                                       'neighbors_cnt': 5,
                                       'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[0]: 2,
                                                                      self.ecvb_lan0_vlan_ids[6]: 3}},
                                      {'segment': self.red_segment,
                                       'sp': self.sp_b,
                                       'rtr_id': self.red_segment_rtr_id,
                                       'area': self.ospf_area,
                                       'interface': self.ecvb_lan_intfs[0] + '.' + str(self.ecvb_lan0_vlan_ids[1]),
                                       'neighbors_cnt': 5,
                                       'no_of_neighbors_on_vlan_id': {self.ecvb_lan0_vlan_ids[1]: 5}}]

        :return:
        """
        for loop_cnt, conf_data in enumerate(sp_ospf_conf_data):
            rtr_id = conf_data['rtr_id']
            area = conf_data['area'] if 'area' in conf_data else ('0.0.0.0')
            segment = conf_data['segment']
            sp = conf_data['sp']
            interface = conf_data['interface']
            # peer_ips = self.preparePeerIps(conf_data['no_of_neighbors_on_vlan_id'])
            # conf_data['peer_ips'] = peer_ips
            self.step.genStep('Configure OSPF on the %s segment on the appliance %s.' % (segment, sp['name']))
            if self.config_custom_ospf_rtmaps:
                redist_map = self.custom_ospf_outbound_rtmaps[loop_cnt]
            elif self.config_mix_of_default_and_custom_ospf_rtmaps:
                redist_map = self.default_ospf_rtmap if (loop_cnt % 2) else self.custom_ospf_outbound_rtmaps[loop_cnt]
            else:
                redist_map = self.default_ospf_rtmap
            rest_data = {"redistMapToOSPF": redist_map, "enable": True, "routerId": rtr_id}
            segment_id = self.get_segment_id(segment)
            appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, sp)
            self.addOspfAreaOnSp(sp, segment, area)
            self.addOspfInterfaceOnSp(sp, interface=interface, segment=segment, area=area)

    def removeOspfOnSp(self, sp_ospf_conf_data):
        """
        Removes OSPF interface, area and then disables OSPF on Ecorg appliance.
        :param sp_ospf_conf_data:
                we can use same data used for the method configOspfOnSp
        :return:
        """
        if sp_ospf_conf_data:
            for conf_data in sp_ospf_conf_data:
                segment = conf_data['segment']
                sp = conf_data['sp']
                self.deleteOspfInterfaceOnSp(sp, segment)
                self.deleteAreasOnSp(sp, segment)
                segment_id = self.get_segment_id(segment)
                self.step.genStep('Disable OSPF on the %s segment on the appliance %s.' % (segment, sp['name']))
                rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, sp)
                rest_data['enable'] = False
                if 'routerId' not in list(rest_data.keys()):
                    rest_data['routerId'] = ('0.0.0.0')
                appliancePostBySp(RestURL.VRF_OSPF_CONFIG_SYSTEM % segment_id, rest_data, sp)

    def addOspfAreaOnSp(self, sp, segment='Default', area=('0.0.0.0'), area_type=0, redist=True, summary=True,
                        trans_role=0):
        """
        Adds the OSPF area on the Ecorg appliance.
        :param sp:
        :param segment:
        :param area:
        :param area_type:
        :param redist:
        :param summary:
        :param trans_role:

        :return:
        """
        self.step.genStep('Configure OSPF Area %s on the %s segment on the appliance %s' % (area, segment, sp['name']))
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, sp)
        rest_data[segment_id][area] = {"area_type": area_type, "redist": redist, "summary": summary,
                                       "translator_role": trans_role}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, rest_data, sp)

    def deleteAreasOnSp(self, sp, segment='Default', areas=None):
        """
        Deletes the ospf areas on the ecorg appliance.
        :param sp:
        :param segment:
        :param areas: list of areas to be deleted, if this parameter is not passed it deletes all the areas.

        :return:
        """
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, sp)
        if not rest_data[segment_id]:
            self.step.genInfo('No areas present.')
            return
        if areas:
            self.step.genStep(
                'Deleting the areas "%s" on the %s segment on the appliance %s.' % (areas, segment, sp['name']))
            for area in areas:
                rest_data[segment_id].pop(area, None)
        else:
            self.step.genStep('Deleting all the Areas on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data[segment_id] = {}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_AREAS % segment_id, rest_data, sp)

    def addOspfInterfaceOnSp(self, sp, interface, segment='Default', cost=1, area=('0.0.0.0'), auth_key='', md5_pwd='',
                             auth_type='None', comment='', priority=1, transmit_delay=1, retransmit_interval=4,
                             hello_interval=10, dead_interval=40, md5_key=0, admin_status=True, bfd=False):
        """
        Adds the OSPF interface on the ecorg appliance.
        :param sp:
        :param interface:
        :param segment:
        :param cost:
        :param area:
        :param auth_key:
        :param md5_pwd:
        :param auth_type:
        :param priority:
        :param transmit_delay:
        :param retransmit_interval:
        :param hello_interval:
        :param dead_interval:
        :param md5_key:
        :param admin_status
        :param bfd

        :return:
        """
        data = {
            "cost": cost,
            "area": area,
            "authKey": auth_key,
            "md5Password": md5_pwd,
            "authType": auth_type,
            "comment": comment,
            "priority": priority,
            "transmitDelay": transmit_delay,
            "retransmitInterval": retransmit_interval,
            "helloInterval": hello_interval,
            "deadInterval": dead_interval,
            "md5Key": md5_key,
            "adminStatus": admin_status,
            "bfdDesired": bfd
        }
        self.step.genStep(
            'Configure OSPF interface "%s" on the %s segment on the appliance %s.' % (interface, segment, sp['name']))
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        rest_data[interface] = data
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)

    def deleteOspfInterfaceOnSp(self, sp, segment='Default', interfaces=None):
        """
        Deletes the OSPF interface on the ecorg appliance.
        :param sp:
        :param segment:
        :param interfaces: list of interfaces, if this parameter is not passed, it will delete all the interfaces

        :return:
        """
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, sp)
        if not rest_data:
            self.step.genInfo('No interfaces present.')
            return
        if interfaces:
            self.step.genStep('Deleting the OSPF interfaces "%s" on the %s segment on the appliance %s.' % (
                interfaces, segment, sp['name']))
            for interface in interfaces:
                rest_data.pop(interface, None)
        else:
            self.step.genStep(
                'Deleting all the OSPF interfaces on the %s segment on the appliance %s.' % (segment, sp['name']))
            rest_data = {}
        appliancePostBySp(RestURL.VRF_OSPF_CONFIG_INTF % segment_id, rest_data, sp)

    def verifyOspfNeighborsStateOnSp(self, ospf_neighbor_count=1, ospf_state='Full', time_out=180):
        """
        Verifies all the OSPF neighbors state is 'Full' or not on all the sps, segments based on self.sp_ospf_conf_data.
        :param time_out:

        :return
        """
        neighbors_state = False
        t = 0
        loop = 1
        while t < time_out:
            total_neighbors = 0
            act_result = []
            self.step.genStep('Verifying OSPF neighbors state: loop %s' % loop)
            for conf_data in self.sp_ospf_conf_data:
                sp = conf_data['sp']
                segment = conf_data['segment']
                total_neighbors += int(conf_data['neighbors_cnt'])
                act_result.extend(self.getOspfNeighborsStateOnSp(sp, segment))
            if act_result:
                if set([ospf_state]) == set(act_result) and len(act_result) == ospf_neighbor_count:
                    neighbors_state = True
                    break
            elif len(act_result) == ospf_neighbor_count:
                neighbors_state = True
                break
            time.sleep(20)
            t += 20
            loop += 1
        self.step.genInfo('Neighbors state: %s' % act_result)
        assert_true(neighbors_state, 'OSPF neighbors state is not as expected on the appliance.')

    def verifyMulticastNeighborsStateOnSp(self, sp, interface, nb_ip, nb_dr_prio=1, find=True, time_out=180):
        """
        Verifies all the OSPF neighbors state is 'Full' or not on all the sps, segments based on self.sp_ospf_conf_data.
        :param time_out:

        :return
        """
        neighbors_state = False if find else True
        t = 0
        loop = 1
        while t < time_out:
            rest_data = applianceGetBySp(RestURL.MULTICAST_NEIGHBORS, sp)
            if rest_data and find:
                for neigh in rest_data:
                    self.step.genInfo(neigh)
                    if neigh['neighborIP'] == nb_ip and neigh['interface'] == interface and \
                            neigh['neighborDRPriority'] == str(nb_dr_prio):
                        neighbors_state = True
                        break
                if neighbors_state:
                    break
            elif rest_data and not find:
                intfs = [i['interface'] for i in rest_data]
                if interface not in intfs:
                    neighbors_state = False
                    break
            time.sleep(20)
            t += 20
            loop += 1
        self.step.genInfo('Neighbors state: {}'.format(rest_data))
        assert_true(neighbors_state == find, 'Multicast neighbors state is not as expected on the appliance.')
        # assert_true(neighbors_state, 'Multicast neighbors state is not as expected on the appliance.')

    def getOspfNeighborsStateOnSp(self, sp, segment='Default', neighbor_ips=[]):
        """
        Gets the OSPF neighbors state on the ecorg appliance.
        :param sp:
        :param segment:
        :param neighbor_ips: list of neighbors ips, if this parameter is not passed, it will get the state of all th neighbors.

        :return neighbors_state:
        """
        segment_id = str(self.get_segment_id(segment))
        rest_data = applianceGetBySp(RestURL.VRF_OSPF_NEIGHBOR_STATE % segment_id, sp)
        neighbors_state = []
        if rest_data:
            if neighbor_ips:
                self.step.genStep('Get the OSPF neighbors "%s" state on the %s segment on the appliance %s.' % (
                    neighbor_ips, segment, sp['name']))
                neighbors = [x for x in rest_data['neighborState'] if x['ip_addr'] in neighbor_ips]
            else:
                self.step.genStep(
                    'Get all the OSPF neighbors state on the %s segment on the appliance %s.' % (segment, sp['name']))
                neighbors = [x for x in rest_data['neighborState']]
            neighbors_state = [x['neighbor_state'] for x in neighbors]
        return neighbors_state

    def config_vrrp(self, prio, vrrp_ip, sps):
        self.step.genStep("Configure vrrp on appliance")
        data_ecv = [{"id": 0,
                     "pkt_trace": False,
                     "adv_timer": 1,
                     "preempt": True,
                     "holddown": 10,
                     "groupId": "1",
                     "auth": lab_credentials.get('vrrp_auth'),
                     "desc": "",
                     "enable": "Up",
                     "priority": prio,
                     "version": 2,
                     "vipaddr": vrrp_ip,
                     "interface": "lan0",
                     "mode": "",
                     "master_transitions": "",
                     "masterip": "",
                     "uptime": "",
                     "vipowner": False,
                     "vmac": ""}]
        appliancePostBySp("vrrp", data_ecv, sp=sps)

    def delete_vrrp(self, sp):
        self.step.genInfo("Delete VRRP in {}".format(sp['name']))
        appliancePostBySp("vrrp", data=[], sp=sp)

    def verify_vrrp(self, sp, mode="master"):
        self.step.genInfo("Verify vrrp state on {} is {}".format(sp['name'], mode))
        for i in range(15):
            vrrp_data = applianceGetBySp("vrrp", sp=sp)[0]
            if vrrp_data['mode'] == mode:
                break
            time.sleep(10)
        assert_equal(vrrp_data['mode'], mode)

    def restore_intf_cli(self, sp_sess, rtr):
        self.step.genInfo("Restoring {} interface on {}".format(rtr, sp_sess.hostname))
        rtr_lines = self.tb_components[sp_sess.hostname]['init_script'].split('\r\n')
        cmds = [cmd for cmd in rtr_lines if rtr in cmd]
        self.execute_sp_cmd(sp_sess, cmds)

    def remove_intf_cli(self, sp_sess, rtr):
        self.step.genInfo("Removing {} interface on {}".format(rtr, sp_sess.hostname))
        cmds = ['no system router {}'.format(rtr)]
        self.execute_sp_cmd(sp_sess, cmds)

    def execute_sp_cmd(self, sp_sess, cmds):
        for cmd in cmds:
            self.step.genInfo(cmd)
            sp_sess.execute(cmd)

    def enable_bfd_globally(self, sp, enable=True, segment="Default", min_tx=300, min_rx=300, multiplier=3):
        segment_id = self.get_segment_id(segment=segment)
        rest_url = RestURL.BFD_CONFIG % segment_id
        rest_data = {
            "enable": enable,
            "minTxInterval": min_tx,
            "minRxInterval": min_rx,
            "detectMultiplier": multiplier
        }
        appliancePostBySp(rest_url, rest_data, sp)

    def verify_global_bfd_config(self, sp, segment="Default", enable=True, min_tx=300, min_rx=300, multiplier=3):
        segment_id = self.get_segment_id(segment=segment)
        rest_url = RestURL.BFD_CONFIG % segment_id
        rest_data = applianceGetBySp(rest_url, sp)
        logging.info(rest_data)
        actual_enable = rest_data['enable']
        actual_min_tx = rest_data['minTxInterval']
        actual_min_rx = rest_data['minRxInterval']
        actual_multiplier = rest_data['detectMultiplier']
        assert_true(actual_enable == enable, "BFD global state for segment %s is incorrect; actual:%s, expected:%s"
                    % (segment, actual_enable, enable))
        assert_true(actual_min_tx == min_tx,
                    "Min Tx Interval is not set correctly for segment %s; actual:%s, expected:%s"
                    % (segment, actual_min_tx, min_tx))
        assert_true(actual_min_rx == min_rx,
                    "Min Rx Interval is not set correctly for segment %s; actual:%s, expected:%s"
                    % (segment, actual_min_rx, min_rx))
        assert_true(actual_multiplier == multiplier,
                    "Threshold/Multiplier is not set correctly for segment %s; actual:%s, expected:%s"
                    % (segment, actual_multiplier, multiplier))

    def config_bfd_vr(self, vrsession, intf_list=None, ospf_pr=None, interval=300, min_rx=300, multiplier=3):
        self.step.genStep("Configure bfd on VR %s" % vrsession.session['name'])
        self.step.genInfo("intf_list = %s, ospf_pr = %s, interval = %s, min_rx = %s, multiplier = %s"
                          % (intf_list, ospf_pr, interval, min_rx, multiplier))
        cmd_list = ['conf t']
        for intf in intf_list:
            cmd_list.append("interface %s" % intf)
            # cmd_list.append("ip ospf bfd strict-mode")
            cmd_list.append("bfd interval %s min_rx %s multiplier %s" % (interval, min_rx, multiplier))
        cmd_list.append("router ospf %s" % ospf_pr)
        cmd_list.append("bfd all-interfaces")
        cmd_list.append("end")
        for cmd in cmd_list:
            vrsession.execute(cmd)

    def unconfig_bfd_vr(self, vrsession, intf_list=None):
        self.step.genStep("Unconfigure bfd on VR %s on interface(s) %s" % (vrsession.session['name'], intf_list))
        cmd_list = ['conf t']
        for intf in intf_list:
            cmd_list.append("interface %s" % intf)
            cmd_list.append("no bfd interval")
            cmd_list.append("no ip ospf bfd strict-mode")
        cmd_list.append("exit")
        cmd_list.append("no router ospf 100")
        cmd_list.append("end")
        for cmd in cmd_list:
            vrsession.execute(cmd)

    def verify_bfd_state(self, sp, segment="Default", local_ip=None, remote_ip=None, local_intf=None, state="Up",
                         iterations=10):
        for i in range(iterations):
            url = RestURL.BFD_STATE
            rest_data = applianceGetBySp(url, sp)
            logging.info("bfd state information: %s" % rest_data)
            vrf_id = self.get_segment_id(segment=segment)
            session_found = False
            for session in rest_data["bfdSessions"]:
                actual_vrf_id = session['vrfId']
                actual_local_ip = session['localAddress']
                actual_remote_ip = session['remoteAddress']
                actual_interface = session['interface']
                if actual_vrf_id == vrf_id and actual_local_ip == local_ip and \
                        actual_remote_ip == remote_ip and actual_interface == local_intf:
                    session_found = True
                    break
            if state == "Up":
                if session_found:
                    break
            elif state == "Down":
                if not session_found:
                    break
            time.sleep(10)
        if state == "Up":
            assert_true(session_found, "BFD session not as expected")
            return session
        elif state == "Down":
            assert_false(session_found, "BFD session not as expected")

    def enable_multicast(self, sps=None, enable=True):
        url = RestURL.MULTICAST_ENABLE
        data = {"enable": enable}
        action = 'enable' if enable else 'disable'
        for sp in sps:
            appliancePostBySp(url, data, sp)
            self.step.genInfo("Multicast %sd on %s" % (action, sp['name']))

    def config_multicast(self, sp, rp, intf_list=None, igmp=False, filter_name=""):
        url = RestURL.MULTICAST_CONFIG
        data = applianceGetBySp(url, sp)
        logging.info(data)
        if "pim" not in data:
            data["pim"] = {}
        if "igmp" not in data:
            data["igmp"] = {}
        data["rp"] = rp
        for intf in intf_list:
            data["pim"][intf] = {"enable": True}
            if igmp:
                data["igmp"][intf] = {"enable": True}
        if filter_name:
            data["filter_name"] = filter_name
        appliancePostBySp(url, data, sp)

    def verify_mcast_routes(self, sp, route_list, status="presence", iterations=30, interval=10):
        if status == "presence":
            self.step.genInfo("Expected routes: %s" % route_list)
        else:
            self.step.genInfo("Not expected routes: %s" % route_list)
        url = RestURL.MULTICAST_ROUTES
        for iter in range(iterations):
            logging.info("Iteration:%s/%s, Interval:%s seconds" % ((iter + 1), iterations, interval))
            output = applianceGetBySp(url, sp)
            self.step.genInfo("Found routes: %s" % output)
            all_found = 1
            not_found_list = []
            for i in range(len(route_list)):
                found = 0
                for j in range(len(output)):
                    if route_list[i]['source'] == output[j]['source'] and route_list[i]['group'] == output[j]['group']:
                        # route entry found, verify inIntf and outIntfList
                        inintf_status = 1
                        outintf_status = 1
                        logging.info("===============================")
                        logging.info("source: %s, group: %s" % (route_list[i]['source'], route_list[i]['group']))
                        logging.info("inintf exp %s, inintf actual %s" % (route_list[i]['inIntf'], output[j]['inIntf']))
                        logging.info("outintf exp %s, outintf actual %s" % (
                        route_list[i]['outIntfList'], output[j]['outIntfList']))
                        if route_list[i]['inIntf'] != output[j]['inIntf']:
                            inintf_status = 0
                        if route_list[i]['outIntfList'] != output[j]['outIntfList']:
                            outintf_status = 0
                        logging.info("in status %s, out status %s" % (inintf_status, outintf_status))
                        logging.info("===============================")
                        if inintf_status and outintf_status:
                            found = 1
                            break
                if not found:
                    not_found_list.append(route_list[i])
                    all_found = 0
                elif status == "absence":
                    break
            if status == "presence" and all_found:
                break
            if status == "absence" and not found:
                break
            time.sleep(interval)
        if status == "presence":
            assert_true(all_found, "Not found routes: %s" % not_found_list)
        if status == "absence":
            assert_false(found, "Found route: %s" % route_list[i])

    def unconfig_multicast(self, sp, rp, intf_list=None, pim=True, igmp=True, filter_name=""):
        url = RestURL.MULTICAST_CONFIG
        data = applianceGetBySp(url, sp)
        logging.info(data)
        if "pim" not in data:
            data["pim"] = {}
        if "igmp" not in data:
            data["igmp"] = {}
        data["rp"] = rp
        for intf in intf_list:
            # data["pim"][intf] = {"enable": False}
            # data["igmp"][intf] = {"enable": False}
            if pim:
                del data['pim'][intf]
            if igmp:
                del data['igmp'][intf]
        if filter_name:
            data["filter_name"] = ""
        appliancePostBySp(url, data, sp)

    def configIPSLAForInterface(self, sp=None, ipsladata=None, interface=None, upaction=None, downaction=None,
                                interval=30):
        self.step.genStep('Add IP SLA rule for Interface monitor on appliance.')
        if sp is None:
            sp = self.sp
        if interface is None:
            interface = self.ipsla_interface
        if upaction is None:
            upaction = self.up_action
        if downaction is None:
            downaction = self.down_action
        if interval is None:
            interval = self.ipsla_interval
        if ipsladata is None:
            ipsladata = {
                self.ipsla_manager: {
                    "operation": {
                        "OPR_port-monitor_3": {
                            "type": "port-monitor",
                            "port-name": interface
                        }
                    },
                    "upAction": upaction,
                    "downAction": downaction,
                    "enable": 'true',
                    "comment": "",
                    "interval": interval,
                    "gms_marked": 'false'
                }
            }
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, sp)

    def checkIPSLAStateUp(self, sp, status="Up", loop=30):
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status to be Up' % i)
            data = self.getIPTrackingStatus(sp)
            if data['Oper Status'] == status:
                self.step.genStep("Oper Status Up ")
                flag = True
                break
            else:
                time.sleep(5)
        assert_true(flag, "Status is not Up over 30 times.")

    def getIPTrackingStatus(self, sp):
        # sess = self.spsessions[2]
        response = self.spsession[sp['name']].execute("show ip-tracking manager")
        lines = response.splitlines()
        status = {}
        for line in lines:
            if ":" in line:
                fields_array = line.split(':')
                status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()
        return status

    def deleteIPSLARule(self, sp, manager=None):
        self.step.genStep('Delete IPSLA rule')
        if manager is None:
            manager = self.ipsla_manager
        url = RestURL.IPSLA_CONFIG_MANAGERS + "/" + manager
        applianceRestDeleteBySp(url, sp)

    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.after()
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            # self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_spa1[0],
            #                            dst_segment=self.vrfs_spa2[0], action="deny")
            # self.deleteIntersegment_DNAT(segment=self.src_segment)
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
