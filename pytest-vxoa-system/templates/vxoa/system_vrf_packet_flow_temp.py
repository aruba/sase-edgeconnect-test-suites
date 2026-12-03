import lab_credentials
import time

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp
from api.common.generatetraffic import createSpecificTgInfos
from api.common.vrcli import *

class SystemVrfPacketFlowTemp(SystemVrfZoneDatapathTemp, FlowsHelpers):
    """
    This is a VRF template for packet flow testcases(basic testcases)
    author: Mayur Chavda
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.tb_components = ApMgmGlobals.getTestbed().testbed['components']
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.sp3 = self.sps[2]
        self.sp4 = self.sps[3]
        self.ecva_wanem_eth1 = self.tb_params['wanem-eth1']
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_src3 = self.drive_data['traffic_src'][2]
        self.traffic_src4 = self.drive_data['traffic_src'][3]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        self.traffic_dst3 = self.drive_data['traffic_dst'][2]
        self.traffic_dst4 = self.drive_data['traffic_dst'][3]
        # self.traffic_dst5 = self.drive_data['traffic_dst'][4]
        # self.traffic_dst6 = self.drive_data['traffic_dst'][5]
        # self.traffic_dst7 = self.drive_data['traffic_dst'][6]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_src_ip3 = self.drive_data['flow_src_ip'][2]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.flow_dst_ip3 = self.drive_data['flow_dst_ip'][2]
        self.flow_dst_ip4 = self.drive_data['flow_dst_ip'][3]
        # self.flow_dst_ip5 = self.drive_data['flow_dst_ip'][4]
        # self.flow_dst_ip6 = self.drive_data['flow_dst_ip'][5]
        self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        self.dnat_dest_ip3 = self.drive_data["dnat_dest_ip"][2]
        self.dnat_dest_ip4 = self.drive_data["dnat_dest_ip"][3]
        # self.dnat_dest_ip5 = self.drive_data["dnat_dest_ip"][4]
        # self.dnat_dest_ip6 = self.drive_data["dnat_dest_ip"][5]
        # self.dnat_dest_ip7 = self.drive_data["dnat_dest_ip"][6]
        # self.lan0_sub_int_ip1 = self.drive_data["lan0_sub_int_ip"][0]
        # self.lan0_sub_int_ip2 = self.drive_data["lan0_sub_int_ip"][1]
        # self.lan0_sub_int_ip3 = self.drive_data["lan0_sub_int_ip"][2]
        # self.lan0_sub_int_ip4 = self.drive_data["lan0_sub_int_ip"][3]
        # self.lan1_sub_int_ip1 = self.drive_data["lan1_sub_int_ip"][0]
        # self.lan1_sub_int_ip2 = self.drive_data["lan1_sub_int_ip"][1]
        # self.lan0_sub_int_flow_ip1 = self.drive_data["lan0_sub_int_flow_ip"][0]
        # self.lan0_sub_int_flow_ip2 = self.drive_data["lan0_sub_int_flow_ip"][1]
        # self.wan0_sub_int_ip = self.drive_data["wan0_sub_int_ip"][0]
        # self.wan0_sub_int_gw = self.drive_data["wan0_sub_int_ip"][1]
        # self.wan0_sub_int_label = self.drive_data["wan0_sub_int_label"][0]
        self.loopback_int = self.drive_data["loopbacks"][0]
        self.loopback_ip_mask = self.drive_data["loopbacks"][1]
        self.Catchall = self.drive_data["BIO"][0]
        self.BIO1 = self.drive_data["BIO"][0]
        self.wan_labels_id = self.get_label_id()
        self.MPLS1 = self.wan_labels_id[self.drive_data['all_wan_labels'][0]]
        self.INET1 = self.wan_labels_id[self.drive_data['all_wan_labels'][2]]
        # self.ports = self.drive_data['ports']
        # self.dnat_rule_id = self.drive_data['dnat_rule_id']
        # self.snat_ip = self.drive_data['snat_ip']
        # self.selfdst_snat_ip = self.drive_data['selfdst_snat_ip'][0]
        # self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        # self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        # self.apply_vrf_interface3 = self.drive_data["apply_vrf_interface"][2]
        self.apply_vrf_interface1 = self.dep_interfaces[3]      # lan0
        self.apply_vrf_interface2 = self.dep_interfaces[5]      # lan1
        self.default_vrf = self.all_segments[0]
        # self.blue_vrf = self.all_segments[3]
        # self.red_vrf = self.all_segments[1]
        # self.blue_zone = self.drive_data['user_zones'][0]
        # self.red_zone = self.drive_data['user_zones'][1]
        self.trust_zone = self.drive_data['user_zones'][0]
        self.untrust_zone = self.drive_data['user_zones'][1]
        self.untrust_lan_zone = self.drive_data['user_zones'][2]
        allZones = self.get_zones()
        zones = [allZones[i]['name'] for i in allZones]
        if self.trust_zone in zones:
            self.trust_zone_id = [key for key, val in allZones.items() if val['name'] == self.trust_zone][0]
        if self.untrust_zone in zones:
            self.untrust_zone_id = [key for key, val in allZones.items() if val['name'] == self.untrust_zone][0]
        # self.interface_type = self.drive_data['interface_type']
        # self.tgs_name=[self.traffic_src1, self.traffic_src2, self.traffic_src3, self.traffic_dst1, self.traffic_dst2, self.traffic_dst3, self.traffic_dst4, self.traffic_dst5, self.traffic_dst6]
        self.tgs_name = [self.traffic_src1, self.traffic_dst1]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        # self.src_ip1 = self.tgs[0]['datapath_ip']
        # self.src_sess2 = self.tgs[1]['tgsess']
        # self.all_src_sess.append(self.src_sess2)
        # self.src_ip2 = self.tgs[1]['datapath_ip']
        # self.src_sess3 = self.tgs[2]['tgsess']
        # self.all_src_sess.append(self.src_sess3)
        # self.src_ip3 = self.tgs[2]['datapath_ip']
        self.dst_sess1 = self.tgs[1]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip1 = self.tgs[1]['datapath_ip']
        # self.dst_sess2 = self.tgs[4]['tgsess']
        # self.all_dst_sess.append(self.dst_sess2)
        # self.dst_ip2 = self.tgs[4]['datapath_ip']
        # self.dst_sess3 = self.tgs[5]['tgsess']
        # self.all_dst_sess.append(self.dst_sess3)
        # self.dst_ip3 = self.tgs[5]['datapath_ip']
        # self.dst_sess4 = self.tgs[6]['tgsess']
        # self.all_dst_sess.append(self.dst_sess4)
        # self.dst_ip4 = self.tgs[6]['datapath_ip']
        # self.dst_sess5 = self.tgs[7]['tgsess']
        # self.all_dst_sess.append(self.dst_sess5)
        # self.dst_ip5 = self.tgs[7]['datapath_ip']
        # self.dst_sess6 = self.tgs[8]['tgsess']
        # self.all_dst_sess.append(self.dst_sess6)
        # self.dst_ip6 = self.tgs[8]['datapath_ip']
        self.traffic_src_sess = self.src_sess1
        self.traffic_dst_sess = self.dst_sess1
        self.wanem_names = [i for i in list(self.tb_components.keys()) if 'wanem' in i]

        # self.sp_names = [sp['name'] for sp in self.sps]

        self.internet_ip = '.'.join(self.tb_params['ecva1-wan1'].split(".")[:3]) + ".1"

        self.security_map_prio = 10
        self.ol_ecva1_catchall = "to_{}_{}".format(self.sp1['name'], self.Catchall)
        self.ol_ecva2_catchall = "to_{}_{}".format(self.sp2['name'], self.Catchall)
        self.ol_ecvb_catchall = "to_{}_{}".format(self.sp3['name'], self.Catchall)
        self.ol_ecvc_catchall = "to_{}_{}".format(self.sp4['name'], self.Catchall)
        self.ul_inet1_ecva_tunnel = "to_{}_INET1-INET1".format(self.sp1['name'])
        self.ul_inet1_ecvb_tunnel = "to_{}_INET1-INET1".format(self.sp3['name'])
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
        self.HA_appliances = [self.sp1['name'], self.sp2['name']]
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepk1 = [app['nePk'] for app in self.appliances if app['hostName'] == self.sp1['name']][0]
        self.nepk2 = [app['nePk'] for app in self.appliances if app['hostName'] == self.sp2['name']][0]
        self.nepk3 = [app['nePk'] for app in self.appliances if app['hostName'] == self.sp3['name']][0]
        self.nepk4 = [app['nePk'] for app in self.appliances if app['hostName'] == self.sp4['name']][0]
        self.nepks = [self.nepk1, self.nepk2, self.nepk3, self.nepk4]
        self.def_acl_prio = 1000    # self.drive_data["def_acl_prio"][0]  # "1000"
        self.def_route_map_prio = 20001     # self.drive_data["def_route_map_prio"][0]  # 20001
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
        self.VR4_G1 = self.tb_params["VR4-G1"]
        #self.vr_names = self.drive_data['vr_names']
        self.ipsec_password = self.drive_data["ipsec_password"][0]
        # self.Non_Def_vrf_names = self.drive_data["Non_default_vrf_names"]
        self.vti_ip_appliance = self.drive_data["vti_ip_appliance"]
        self.vti_ip_vr = self.drive_data["vti_ip_vr"]
        self.bgp_router_id = self.drive_data["bgp_router_id"]
        # self.tg_ip = self.drive_data["tg_ip"]
        self.bgp_asn_no = self.drive_data["bgp_asn_no"]
        self.vti_ip_nw = self.drive_data["vti_ip_nw"]
        self.vti_interface = self.drive_data["vti_interface"]
        self.hub_site = False
        self.external_ip = self.drive_data['external_ip'][0]

        self.init()  # Testcase specific init will override this
        self.beyond9200 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0412')))
        self.beyond9000 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0386')))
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
        data_to_post ={"options":{"activeMap":"map1"},"data":{"map1":{"prio":
                       {"10":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"tcp-only","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"acl":"","protocol":"icmp"}}},
                       "20":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"tcp-only","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"acl":"","protocol":"tcp"}}},
                       "30":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"tcp-only","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":64000000,"l2w_buf_max":64000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"acl":"","protocol":"udp"}}},
                       "10020":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"ssl","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":4000000,"l2w_buf_max":4000000,"tcp_coalesce":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_mss_cap":1,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty": 1,"tcp_persistdrop":120,"tcp_lanside_wsfclamp":0,"tcp_keepidle":600,"tcp_keepcnt":8,"tcp_keepintvl":30}}},"match":{"0":{"acl":"","protocol":"tcp","either_port": "443"}}},
                       "10070": {"comment": "", "set":{ "0": {"payload_ena": True, "proxy_type": "tcp-only","netmem_mode": 1,"header_ena": True,"adv_options": {"wan_congestion_control": 2, "wan_window_scale_factor": 8,"slow_lan_threshold": 9, "w2l_buf_max": 4000000,"l2w_buf_max": 4000000, "tcp_coalesce": 1, "tcp_lan_opt": 1,"tcp_rpol_override": 1, "tcp_auto_reset": 0, "tcp_mss_cap": 1,"tcp_ibl": 0, "tcp_e2efin": 1, "tcp_slowlan_winpenalty": 1,"tcp_persistdrop": 120, "tcp_lanside_wsfclamp": 0,"tcp_keepidle": 600, "tcp_keepcnt": 8, "tcp_keepintvl": 30}}},"match": {"0": {"acl": "", "protocol": "tcp", "either_port": "9100"}}},
                        "65535":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"tcp-only","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":4000000,"l2w_buf_max":4000000,"tcp_coalesce":1,"tcp_mss_cap":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty":1,"tcp_lanside_wsfclamp":0,"tcp_persistdrop":120,"tcp_keepintvl":30,"tcp_keepcnt":8,"tcp_keepidle":600}}},"match":{"0":{"acl":""}}}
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
            "map1":{
                "10":"",
                "20":"",
                "30":""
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
            data={"wan":{"1":{"name":"MPLS1","active":'true',"topology":0}, "2":{"name":"INET1","active":'true',"topology":0},
                         "3":{"name":"LTE","active":'true',"topology":0}, "6":{"name":"MPLS2","active":'true',"topology":0},
                         "7":{"name":"INET2","active":'true',"topology":0}},
                  "lan":{"4":{"name":"Voice","active":'true',"topology":0}, "5":{"name":"Data","active":'true',"topology":0}}}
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
        for ind,info in enumerate(int_data['ifInfo']):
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
            for ind,val in enumerate(all_ul_tunnels):
                if ul_tun_config[val]['alias'] == ul_tunnel:
                    return val

    def addRoutePolicy(self, sp, priority=10, acl_name='ACL1', auto_mod='default', down_action='pass-through', tun_pri=None):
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
        new_rule['match']['0']['acl'] = ""    # '{}'.format(acl_name)
        new_rule['comment'] = 'Added by packet flow automation'
        cur_maps['data']['map1']['prio'].update({'{}'.format(priority): new_rule})
        #appliancePostBySp(RestURL.ROUTE_MAPS, cur_maps, sp)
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
            time.sleep(2)

    def configVR(self, vrsess, cmd_list=""):
        self.step.genInfo("Configuring VR")
        list(map(lambda x: vrsess.execute(x), cmd_list))

    def configIpsecTunnelVR(self, vr_session, tunnel_name, tunnel_ip, local_ip, remote_ip, ipsec_profile=None):
        self.step.genStep("Configuring {} tunnel on VR".format(tunnel_name))
        if ipsec_profile == None:
            ipsec_profile = "VTI"
        cmd_list1 = ["conf t",
                     "no interface "+tunnel_name]
        self.configVR(vr_session, cmd_list1)

        time.sleep(3)

        cmd_list = ["conf t",
                    "interface "+tunnel_name,
                    "ip address "+tunnel_ip+ (" 255.255.255.0"),
                    "tunnel source "+local_ip,
                    "tunnel mode ipsec ipv4",
                    "tunnel destination "+remote_ip,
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
                     "no interface "+tunnel_name,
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

    def createVTIInterfaceCLI(self, spsession, local_ip="", ipsec_tunnel="", vti_interface="", interface_type="wan", vrf_name ="Default",zone_name="Default"):
        self.step.genStep("Configuring VTI interface {} on appliance".format(vti_interface))
        vrf_id=self.get_segment_id(vrf_name)
        zone_id=self.get_zone_id_vrf(vrf_name,zone_name)
        self.step.genInfo("Zone Id of VRf Name %s is %d" % (vrf_name,zone_id))
        #interface vti0 virtual vti ipaddress <redacted-ip> netmask 255.255.255.0 tunnel VR2_IPSEC2
        spsession.execute("no interface %s virtual vti" % (vti_interface))
        time.sleep(10)
        spsession.execute(("interface %s virtual vti ipaddress %s netmask 255.255.255.0 tunnel %s") % (vti_interface, local_ip, ipsec_tunnel))
        spsession.execute(
            "internal set modify - /net/if2/config/virtual/vti/%s/vrf_id value uint16 %d" % (vti_interface, vrf_id))
        spsession.execute("internal set modify - /net/if2/config/virtual/vti/%s/zone value uint16 %d" % (vti_interface, int(zone_id)))
        spsession.execute("internal set modify - /net/if2/config/virtual/vti/%s/side value string %s" % (vti_interface, interface_type))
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

    def createVTI(self, sp=None, vtidata=None, vti_name=None, tunnel_name=None, vti_ip=None, mask=None, side="wan", zone_id=0, label=""):
        self.step.genStep('Create vti interface {} on appliance'.format(vti_name))
        if sp is None:
            sp = self.sp
        if tunnel_name is None:
            tunnel_name = self.ipsla_thirdparty_tunnel
        if vti_ip is None:
            vti_ip = self.vti_ip
        if mask is None:
            mask = self.vti_mask
        if vtidata is None:
            vtidata = {
                vti_name: {
                    "ipaddr": vti_ip,
                    "nmask": mask,
                    "tunnel": tunnel_name,
                    "side":side,
                    "label": label,
                    "zone": zone_id,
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
            data = {"prefix": {subnet: {"nhop": {self.internet_ip: {"interface": {self.dep_interfaces[1]: {"dir": "ANY", "metric": metric}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, data, sp)
        time.sleep(5)
        routeTable = applianceGetBySp(RestURL.SUBNETS3_CONFIGURED, sp)
        self.step.genInfo(routeTable)

    def delSubnets(self, sp, subnets=None, data=[]):
        self.step.genStep("Delete subnet under route page")
        if not data:
            if subnets is None:
                if self.beyond9000:
                    data = [('no subnet 0.0.0.0/0 segment Default nexthop %s interface %s') % (self.internet_ip, self.dep_interfaces[1])]
                else:
                    data = [('no subnet 0.0.0.0/0 nexthop %s interface %s') % (self.internet_ip, self.dep_interfaces[1])]
        list(map(lambda x: sp.execute(x), data))

    def applyOverlayWithHub(self, sps, bio, hub_nepk):
        self.step.genStep("Apply BIO with Hub configuration on appliances")
        if sps is None:
            sps = self.sps
        # remove hub and apply mesh
        self.step.genStep("Restore all appliances to Role Mesh.")
        list(map(lambda id: postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % id, {"id": id, "networkRole": 0}), self.nepks))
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

    def add_ipf_rule(self, sp=None, ipf_data=None, src_subnet=("0.0.0.0/0"), dst_subnet=("0.0.0.0/0"), dst_port="", protocol="", target_ip="", target_port="", src_int="", vrf="Default"):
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
        loopback_cli = ["conf t", "no interface "+loobback, "end"]
        for x in loopback_cli:
            self.step.genInfo(x)
            vrsession.execute(x)

    def configBGPVR(self, session, neighbor=None, asn=100, remote_asn=100, via_loopback=True, from_interface="", append=False):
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
        #session.execute("redistribute static")
        session.execute("neighbor %s remote-as %d" % (neighbor, remote_asn))
        if asn != remote_asn:
            session.execute("neighbor %s ebgp-multihop 3" % neighbor)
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

    def configBGPAppliance(self, session, router_id=(lab_credentials.get('ip_0013')), neighbor=None, asn=0, remote_asn=50, vti_interface="vti0", adjacency="single-hop"):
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
            # self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_sp1[0],
            #                            dst_segment=self.vrfs_sp2[0], action="deny")
            # self.deleteIntersegment_DNAT(segment=self.src_segment)
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)