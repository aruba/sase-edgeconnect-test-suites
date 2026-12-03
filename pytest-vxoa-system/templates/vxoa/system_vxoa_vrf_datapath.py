from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.appliancerestsession import RestURL, applianceGetBySp, appliancePostBySp  # added
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from conftest import assert_equal, assert_true, assert_not_equal


class SystemVrfDatapathTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    VRF template for Datapath testcases
    author: D.Daneswari
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sp1 = ApMgmGlobals.getApplianceByIndex(self.drive_data['appliances'][0])
        self.sp2 = ApMgmGlobals.getApplianceByIndex(self.drive_data['appliances'][1])
        testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.sp1_lan_ips = [testbed_params[key] for key in self.drive_data['sp1_lan_ips']]
        self.sp2_lan_ips = [testbed_params[key] for key in self.drive_data['sp2_lan_ips']]
        self.sp1_wan_ips = [testbed_params[key] for key in self.drive_data['sp1_wan_ips']]

        self.tgs_name = self.drive_data['tgs']
        self.tgs = [testbed_params[key] for key in self.drive_data['tgs_ips']]

        self.lan_ifaces = self.drive_data['lan_interfaces']
        self.appA_lan_ifaces = self.drive_data['appA_lan_interfaces']
        self.appB_lan_ifaces = self.drive_data['appB_lan_interfaces']
        self.lan0_subiface_ip =self.drive_data["lan0_subiface_ip"]  #list having spa1 lan0 ip and spa2 lan0 ip
        self.lan1_subiface_ip =self.drive_data["lan1_subiface_ip"] #list having spa1 lan1 ip and spa2 lan1 ip
        self.lan2_subiface_ip =self.drive_data["lan2_subiface_ip"] #list having spa1 lan2 ip and spa2 lan2 ip
        self.lan0_vlan =self.drive_data["lan0_vlan"] #lan0 vlan number considered same for both spa1, spa2
        self.lan1_vlan =self.drive_data["lan1_vlan"] #lan0 vlan number Considered same for both spa1, spa2
        self.lan2_vlan =self.drive_data["lan2_vlan"] #lan0 vlan number Considered same for both spa1, spa2

        self.wan_ifaces = self.drive_data['wan_interfaces']
        self.wan0_subiface_ip = self.drive_data["wan0_subiface_ip"]  # list having spa1 wan0 ip and spa2 wan0 ip
        self.wan0_vlan = self.drive_data["wan0_vlan"]  # wan0 vlan number considered same for both spa1, spa2
        self.wan1_vlan = self.drive_data["wan1_vlan"]  # wan0 vwan number Considered same for both spa1, spa2
        self.ports = self.drive_data["ports"]  # wan0 vwan number Considered same for both spa1, spa2
        self.rtr_id = self.drive_data["rtr_id"] #router ID required to add blan iface

        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")
        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        logger.info(self.appliances)
        self.nepks = map(lambda x: x['nePk'], self.appliances)
        self.rest = GmsRest()
        if "GBOGA" in self.appliances[0]["hostName"]:
            for ec in self.appliances:
                if "ECVA" in ec["hostName"]:
                    self.netpk1 = self.rest.getAppliancesNepk(ec["hostName"])
                elif "ECVB" in ec["hostName"]:
                    self.netpk2 = self.rest.getAppliancesNepk(ec["hostName"])
            self.nepks=[self.netpk2,self.netpk1]
            logger.info(self.nepks)

    def create_route_policies(self, spa):
        '''
        Adds a rule to map1,
        select application ICMP, TCP,UDP
        traffic via underlay tunnel
        :return:
        '''
        self.step.genStep("post data to add new map1 to routepolicy")
        underlay_tunnels = applianceGetBySp(RestURL.TUNNELS, spa)
        for tunnel_id, tunnel in list(underlay_tunnels.items()):
            if tunnel['gms_marked'] and tunnel['admin'] == 'up' and self.all_wan_labels[0] in tunnel["alias"]:
                underlay_tunnel, underlay_tunnel_name = tunnel_id, tunnel["alias"]
                break
        data_to_post = {"options": {"activeMap": "map1"},
                    "data": {"map1": {"self": "map1","prio": {"10": {"self": 10, "comment": "", "gms_marked": False,
                     "match": {"0": {"self": 0, "acl": "", "protocol": "icmp"}},
                    "set": {"0": {"self": 0,"auto_ena": False,"auto_mod": "default","auto_overlay": 0,"auto_prefif": "none","down_action": "pass-through","drop_ena": False ,
                    "passthru_ena": False,"passthru_shape_ena": True,"peer": "","tun_pri": underlay_tunnel}}},
                    "20": { "self": 20,"comment": "","gms_marked": False,
                    "match": {"0": { "self": 0,"acl": "", "protocol": "tcp"}},
                    "set": { "0": { "self": 0,"auto_ena": False,"auto_mod": "default","auto_overlay": 0,"auto_prefif": "none","down_action": "pass-through","drop_ena": False ,
                    "passthru_ena": False,"passthru_shape_ena": True,"peer": "","tun_pri": underlay_tunnel}}},
                    "30": {"self": 30, "comment": "", "gms_marked": False,
                    "match": { "0": {"self": 0, "acl": "", "protocol": "udp"}},
                    "set": {"0": {"self": 0,"auto_ena": False,"auto_mod": "default","auto_overlay": 0,"auto_prefif": "none","down_action": "pass-through","drop_ena": False ,
                    "passthru_ena": False,"passthru_shape_ena": True,"peer": "","tun_pri": underlay_tunnel}}},
                    "65535": {"self": 65535,"comment": "","gms_marked": False,"match": { "0": {"self": 0, "acl": ""}},"set": {"0": {"self": 0,"auto_ena": True,"auto_mod": "default","auto_overlay": 0,"auto_prefif": "none","down_action": "pass-through","drop_ena": False,
                    "passthru_ena": False,"passthru_shape_ena": True,"peer": "","tun_pri": ""}}}}}}}
        appliancePostBySp(RestURL.ROUTE_MAPS, data_to_post, spa)
        return underlay_tunnel_name

    def del_route_policies(self,spa):
        '''
        To delete added 10,20,30 priority rules in 'map1'.
        :param spa:
        :return:
        '''
        self.step.genStep("Delete route policies.")
        data_to_post = {
            "map1":{
                "10":"",
                "20":"",
                "30":""
        }
        }
        appliancePostBySp(RestURL.ROUTE_MAP_DELETE, data_to_post, spa)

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

    def check_defaultIntersegment_SNAT(self):
        """
        Rest API returns empty dict if all segment's SNAT rule is enabled
        if any of snat rule is disabled then rest api returns non empty dict.
        :return:
        """
        self.step.genStep("Checking whether SNAT rule enabled for all segments")
        snat_data = getGmsRestSession(GmsRestURL.VRF_SNAT)
        assert_true(snat_data=={},"Few snat rules are disabled: %s"%snat_data)


    def GetFlowWithVrfId1(self,netpk=None,src=None,dst=None,protocol=None,port=None,vrf1=None,vrf2=None,dscp="any",zone1=None,zone2=None,nouptime=None,dest_port=None,uptime=None,start_time=None,end_time=None):
        #get specific flow details with sequence id and flow id
        if vrf1 and port:
            self.url="flow?"+"nePk="+netpk+"&ip1="+src+"&ip2="+dst+"&port2="+port+"&ipEitherFlag=true&portEitherFlag=true&vrf1="+str(vrf1)+"&vrf2="+str(vrf2)+"&protocol="+protocol+"&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=last5m&bytes=total&duration=any"
        elif vrf1 and zone1:
            self.url="flow?"+"nePk="+netpk+"&ip1="+src+"&ip2="+dst+"&ipEitherFlag=true&portEitherFlag=true&vrf1="+str(vrf1)+"&vrf2="+str(vrf2)+"&protocol="+protocol+"&dscp=any&zone1="+str(zone1)+"&zone2="+str(zone2)+"&filter=all&edgeHA=false&builtIn=false&uptime=last5m&bytes=total&duration=any"
        elif vrf1:
            self.url="flow?"+"nePk="+netpk+"&ip1="+src+"&ip2="+dst+"&ipEitherFlag=true&portEitherFlag=true&vrf1="+str(vrf1)+"&vrf2="+str(vrf2)+"&protocol="+protocol+"&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=last5m&bytes=total&duration=any"
        elif nouptime and dest_port:
            self.url="flow?"+"nePk="+netpk+"&ip1="+src+"&ip2="+dst+"&port2="+dest_port+"&ipEitherFlag=true&portEitherFlag=true&protocol="+protocol+"&dscp=any&filter=all&edgeHA=false&builtIn=false&bytes=total&duration=any"
        elif uptime and start_time and end_time:
            self.url = "flow?"+"nePk="+netpk+"&ip1="+src+"&ip2="+dst+"&&port2="+dest_port+"&termStartTime="+str(start_time)+"000&termEndTime="+str(end_time)+"000&ipEitherFlag=true&portEitherFlag=true&protocol=tcp&dscp=any&filter=all&edgeHA=false&builtIn=falsec&uptime=termCustom&&bytes=total&duration=any&&maxFlows=10000&_=1636524414110"
        else:
            self.url="flow?"+"nePk="+netpk+"&ip1="+src+"&ip2="+dst+"&ipEitherFlag=true&portEitherFlag=true&protocol="+protocol+"&dscp=any&filter=all&edgeHA=false&builtIn=false&uptime=last5m&bytes=total&duration=any"
        logger.info(self.url)
        self.af1 = getGmsRestSession(self.url)
        logger.info(self.af1)
        if len(self.af1["flows"])>=1:
            for i in self.af1["flows"]:
                if dst in i:
                    id=i[0]
                    seq=i[1]
                    break
                else:
                    return False
            self.getflowurl = "flow/flowDetails2?"+"nePk=" + netpk + "&id=" + str(id) + "&seq=" + str(seq)
            self.af2 = getGmsRestSession(self.getflowurl)
            logger.info(self.af2)
            return self.af2
        else:
            logger.info("Flow not found")
            return False