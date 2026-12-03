import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.generatetraffic import createSpecificTgInfos

class SystemVrfZoneDatapathTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a VRF template for ZBF testcases(basic testcases)
    author: Anil Rao
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.ecva_wanem_eth1 = self.drive_data['wanem_ip'][0]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_src3 = self.drive_data['traffic_src'][2]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        self.traffic_dst3 = self.drive_data['traffic_dst'][2]
        self.traffic_dst4 = self.drive_data['traffic_dst'][3]
        self.traffic_dst5 = self.drive_data['traffic_dst'][4]
        self.traffic_dst6 = self.drive_data['traffic_dst'][5]
        self.traffic_dst7 = self.drive_data['traffic_dst'][6]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_src_ip3 = self.drive_data['flow_src_ip'][2]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.flow_dst_ip3 = self.drive_data['flow_dst_ip'][2]
        self.flow_dst_ip4 = self.drive_data['flow_dst_ip'][3]
        self.flow_dst_ip5 = self.drive_data['flow_dst_ip'][4]
        self.flow_dst_ip6 = self.drive_data['flow_dst_ip'][5]
        self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        self.dnat_dest_ip3 = self.drive_data["dnat_dest_ip"][2]
        self.dnat_dest_ip4 = self.drive_data["dnat_dest_ip"][3]
        self.dnat_dest_ip5 = self.drive_data["dnat_dest_ip"][4]
        self.dnat_dest_ip6 = self.drive_data["dnat_dest_ip"][5]
        self.dnat_dest_ip7 = self.drive_data["dnat_dest_ip"][6]
        self.lan0_sub_int_ip1 = self.drive_data["lan0_sub_int_ip"][0]
        self.lan0_sub_int_ip2 = self.drive_data["lan0_sub_int_ip"][1]
        self.lan0_sub_int_ip3 = self.drive_data["lan0_sub_int_ip"][2]
        self.lan0_sub_int_ip4 = self.drive_data["lan0_sub_int_ip"][3]
        self.lan1_sub_int_ip1 = self.drive_data["lan1_sub_int_ip"][0]
        self.lan1_sub_int_ip2 = self.drive_data["lan1_sub_int_ip"][1]
        self.lan0_sub_int_flow_ip1 = self.drive_data["lan0_sub_int_flow_ip"][0]
        self.lan0_sub_int_flow_ip2 = self.drive_data["lan0_sub_int_flow_ip"][1]
        self.wan0_sub_int_ip = self.drive_data["wan0_sub_int_ip"][0]
        self.wan0_sub_int_gw = self.drive_data["wan0_sub_int_ip"][1]
        self.wan0_sub_int_label = self.drive_data["wan0_sub_int_label"][0]
        self.loopback_int = self.drive_data["loopbacks"][0]
        self.loopback_ip_mask = self.drive_data["loopbacks"][1]
        self.Catchall = self.drive_data["BIO"][0]
        self.ports = self.drive_data['ports']
        self.dnat_rule_id = self.drive_data['dnat_rule_id']
        self.snat_ip = self.drive_data['snat_ip']
        self.selfdst_snat_ip = self.drive_data['selfdst_snat_ip'][0]
        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        self.apply_vrf_interface3 = self.drive_data["apply_vrf_interface"][2]
        self.blue_segment = self.drive_data['all_segments'][0]
        self.red_segment = self.drive_data['all_segments'][1]
        self.blue_zone = self.drive_data['user_zones'][0]
        self.red_zone = self.drive_data['user_zones'][1]
        self.interface_type = self.drive_data['interface_type']
        self.tgs_name=[self.traffic_src1, self.traffic_src2, self.traffic_src3, self.traffic_dst1, self.traffic_dst2, self.traffic_dst3, self.traffic_dst4, self.traffic_dst5, self.traffic_dst6]
#        self.tgs_name = [self.traffic_src1, self.traffic_dst1]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_ip1 = self.tgs[0]['datapath_ip']
        self.src_sess2 = self.tgs[1]['tgsess']
        self.all_src_sess.append(self.src_sess2)
        self.src_ip2 = self.tgs[1]['datapath_ip']
        self.src_sess3 = self.tgs[2]['tgsess']
        self.all_src_sess.append(self.src_sess3)
        self.src_ip3 = self.tgs[2]['datapath_ip']
        self.dst_sess1 = self.tgs[3]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip1 = self.tgs[3]['datapath_ip']
        self.dst_sess2 = self.tgs[4]['tgsess']
        self.all_dst_sess.append(self.dst_sess2)
        self.dst_ip2 = self.tgs[4]['datapath_ip']
        self.dst_sess3 = self.tgs[5]['tgsess']
        self.all_dst_sess.append(self.dst_sess3)
        self.dst_ip3 = self.tgs[5]['datapath_ip']
        self.dst_sess4 = self.tgs[6]['tgsess']
        self.all_dst_sess.append(self.dst_sess4)
        self.dst_ip4 = self.tgs[6]['datapath_ip']
        self.dst_sess5 = self.tgs[7]['tgsess']
        self.all_dst_sess.append(self.dst_sess5)
        self.dst_ip5 = self.tgs[7]['datapath_ip']
        self.dst_sess6 = self.tgs[8]['tgsess']
        self.all_dst_sess.append(self.dst_sess6)
        self.dst_ip6 = self.tgs[8]['datapath_ip']
        self.init()  # Testcase specific init will override this
        self.beyond9200 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0412')))
        self.beyond9600 = compareApplianceVersion(self.allspsessions[1], (lab_credentials.get('ip_0444')))
        if self.beyond9200:
            self.priority_map_number = "65400"
        else:
            self.priority_map_number = "65500"
        if self.beyond9600:
            self.priority_map_number = "64200"
        self.step.genInfo("Completed Initial setup")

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