from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.generatetraffic import createSpecificTgInfos
from api.common.vrcli import *

class SystemVxoaNATTE827Temp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a template for CFD: TE-827 (VXOA-60529)
    author: Anil Rao
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.traffic_src = self.drive_data['traffic_src'][0]
        self.traffic_src1 = self.drive_data['traffic_src'][1]
        self.traffic_dst = self.drive_data['traffic_dst'][0]
        self.traffic_wanem = self.drive_data['traffic_wanem'][0]
        self.flow_dst_ip = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][1]
        self.loopback_int = self.drive_data["loopbacks"][0]
        self.loopback_ip_mask = self.drive_data["loopbacks"][1]
        self.blue_segment = self.drive_data['all_segments'][0]
        self.red_segment = self.drive_data['all_segments'][1]
        self.blue_zone = self.drive_data['user_zones'][0]
        self.red_zone = self.drive_data['user_zones'][1]
        self.Catchall = self.drive_data["BIO"][0]
        self.ecva_lan0 = self.tb_params["ecva-lan0"]
        self.ecvb_lan0 = self.tb_params["ecvb-lan0"]
        self.ecva_lan0_nw = self.drive_data['ecva_lan0_nw'][0]
        self.internal_nw_10 = self.drive_data['internal_nw_10'][0]
        self.ecva_wan1_ip = self.drive_data['ecva_wan1_ip'][0]
        self.ecva_lan0_ip = self.drive_data['ecva_lan0_ip'][0]
        self.wanem_mgmt_ip = self.drive_data['wanem_mgmt_ip'][0]
        self.pool_ip = self.drive_data['pool_ip'][0]

        self.all_wanem_sess = []
        self.wanem_name = [self.traffic_wanem]
        if self.wanem_name:
            wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
            for wanem in wanems:
                if self.wanem_name[0] in wanem['name']:
                    self.wanem_sess = session.Wan_Emulator(wanem, ssh_private_key=None)
                    self.all_wanem_sess.append(self.wanem_sess)

        self.tgs_name=[self.traffic_src, self.traffic_src1, self.traffic_dst]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_ip1 = self.tgs[0]['datapath_ip']
        self.src_sess2 = self.tgs[1]['tgsess']
        self.all_src_sess.append(self.src_sess2)
        self.src_ip2 = self.tgs[1]['datapath_ip']
        self.dst_sess1 = self.tgs[2]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip1 = self.tgs[2]['datapath_ip']

        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def set_label(self, data=None):
        '''
        This method is used to post interface labels data to Orchestrator
        :param data: Interface labels data
        :return: None
        '''
        if data == None:
            data={"wan":{"1":{"name":"MPLS1","active":'true',"topology":0}, "2":{"name":"INET1","active":'true',"topology":0},
                         "3":{"name":"LTE","active":'true',"topology":0}, "6":{"name":"MPLS2","active":'true',"topology":0},
                         "7":{"name":"INET2","active":'true',"topology":0}},
                  "lan":{"4":{"name":"Voice","active":'true',"topology":0}, "5":{"name":"Data","active":'true',"topology":0}}}
        try:
            postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)
            self.step.genInfo("Waiting for interface labels to get applied to appliances")
            time.sleep(60)
            self.step.genStep("Interface labels applied successfully to Appliances")
        except Exception as e:
            self.step.genStep("Exception found: {}".format(e))

    def enableSubnetSharing_sps(self, sps=None, add_local_lan=True, add_local_wan=True, add_local_metric=0, rtmap_to_subshare="default_rtmap_to_subsh",
                                     add_local_communities=False, local_communities="", local_asn_filter=False):
        self.step.genStep("Enabling Subnet sharing for all SPs")
        if sps is None:
            sps = self.sps
        subnet_data = {"auto_subnet": {"self": True, "add_local_lan": add_local_lan, "add_local_wan": add_local_wan, "add_local_metric": add_local_metric, 
                                        "rtmap_to_subshare": rtmap_to_subshare, "add_local_communities": add_local_communities,
                                        "local_communities": local_communities, "local_asn_filter": local_asn_filter}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subnet_data, x), sps))
        self.step.genInfo("Subnet sharing enabled for all SPs")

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

    def add_ipf_rule(self, sp=None, ipf_data=None, src_subnet="0.0.0.0/0", dst_subnet="0.0.0.0/0", dst_port="", protocol="", target_ip="", target_port="", src_int="", vrf="Default"):
        self.step.genStep("Adding new IPF rules to the appliance for destination VRF {}".format(vrf))
        if sp is None:
            sp = self.sps[0]
        if ipf_data is None:
            seg_id = 0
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
        self.step.genInfo("Waiting for IPF rules to get applied to appliances")
        time.sleep(60)
        self.step.genInfo("New IPF rules added to the appliance")

    def del_ipf_rule(self, sp=None):
        self.step.genStep("Delete IPF rules from the appliance")
        if sp is None:
            sp = self.sps[0]
        ipf_data = []
        appliancePostBySp(RestURL.VRF_INBOUND_PORT_FORWARDING, ipf_data, sp)
        self.step.genInfo("Waiting for IPF rules to get deleted from appliances")
        time.sleep(60)
        self.step.genInfo("IPF rules deleted from the appliance")

    def modify_internal_subnets(self, value="ipv4", subnet_to_add="", subnet_to_remove=""):
        '''
            This method modifies the internal subnet in BIO
            value: "ipv4"/"ipv6" 
            subnet_to_add: subnet to be added in internal subnet under value(ipv4/ipv6) list
            subnet_to_remove: subnet to be removed in internal subnet under value(ipv4/ipv6) list
        '''
        data = getGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2)
        if value in list(data.keys()):
            data[value] = list([x.replace(subnet_to_remove, subnet_to_add) for x in data[value]])
        else:
            self.step.genInfo("{} not found in internal subnet data".format(value))

        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, data)
        self.step.genInfo("Waiting for internal subnets to get applied to appliances")
        time.sleep(60)

    def create_nat_pool(self, sp=None, pool_id=None, direction="outbound", name="Test", pat=1, subnet="0.0.0.0/0", comment=""):
        '''
        Create NAT pool
        pool_id: Pool ID of the NAT pool
        direction: direction of NAT (inbound/outbound)
        name: NAT pool name
        subnet: Subnet to be NATed
        '''
        self.step.genStep("Create NAT pool in the appliance")
        if sp is None:
            sp = self.sps[0]
        if pool_id is None:
            pool_id = str(random.randint(1, 100))
        nat_pool_data = {
            pool_id: {
              "comment": comment,
              "dir": direction,
              "name": name,
              "pat": pat,
              "subnet": subnet
            }
        }
        appliancePostBySp(RestURL.NAT_POOL_POST, nat_pool_data, sp)
        self.step.genInfo("Waiting for NAT pool data to get applied to appliances")
        time.sleep(60)
        self.step.genStep("NAT pool created in the appliance")

    def create_nat_rule(self, sp=None, map_name=None, priority="10", intf="any", proto="any", src_subnet="0.0.0.0/0", dst_subnet="0.0.0.0/0", dst_port="", direction="inbound", comment="", pool_name=None, trans_src=None, trans_dst="", trans_dport=""):
        '''
        Create NAT rule
        '''
        if sp is None:
            sp = self.sps[0]
        if pool_name is None:
            data_pool = applianceGetBySp(RestURL.NAT_POOL_POST, sp)
            if data_pool is not None:
                pool_id = list(data_pool.keys())[0]
            else:
                self.step.genStep("Please create NAT pool before fetching pool ID")
        else:
            pool_id = self.get_pool_id_by_pool_name(sp, pool_name)
        if map_name is None:
            map_name = "map1"
        if trans_src is None:
            trans_src = str(pool_id)
        nat_rule_data = {
          map_name: {
            "prio": {
              priority: {
                "match": {
                  "intf": intf,
                  "proto": proto,
                  "src_subnet": src_subnet,
                  "dst_subnet": dst_subnet,
                  "dst_port": dst_port
                },
                "dir": direction,
                "comment": comment,
                "set": {
                  "trans_src": trans_src,
                  "trans_dst": trans_dst,
                  "trans_dport": trans_dport
                }
              }
            }
          }
        }
        self.step.genInfo(f"Data to post nat rule:{nat_rule_data}\n and url {RestURL.NAT_SET_MAPS}")
        appliancePostBySp(RestURL.NAT_SET_MAPS, nat_rule_data, sp)
        self.step.genInfo("Waiting for NAT rules to get applied to appliances")
        time.sleep(60)
        self.step.genStep("NAT rule created in the appliance")

    def delete_nat_rule(self, sp=None, map_name=None):
        '''
        This method is used to delete NAT rule with map_name
        '''
        self.step.genStep("Delete NAT rule in the appliance")
        if sp is None:
            sp = self.sps[0]
        if map_name is None:
            nat_rule_data = applianceGetBySp(RestURL.NAT_SET_MAPS, sp)
            if nat_rule_data is not None:
                map_name = list(nat_rule_data.keys())[0]
        applianceRestDeleteBySp(RestURL.NAT_MAPS_MAPNAME %map_name, sp)
        self.step.genInfo("Waiting for NAT rules to get applied to appliances")
        time.sleep(60)
        self.step.genStep("NAT rule with map name {} deleted in the appliance".format(map_name))

    def delete_nat_pool(self, sp=None, pool_name=None):
        '''
        Delete NAT pool
        pool_id: Pool ID of the NAT pool to be deleted
        '''
        self.step.genStep("Delete NAT pool in the appliance")
        if sp is None:
            sp = self.sps[0]
        if pool_name is None:
            data_pool = applianceGetBySp(RestURL.NAT_POOL_POST, sp)
            if data_pool is not None:
                pool_id = list(data_pool.keys())[0]
            else:
                self.step.genStep("Please pass pool ID to delete NAT pool")
        else:
            pool_id = self.get_pool_id_by_pool_name(sp, pool_name)
        applianceRestDeleteBySp(RestURL.NAT_POOL %pool_id, sp)
        self.step.genInfo("Waiting for NAT pool to get deleted from appliances")
        time.sleep(60)
        self.step.genStep("NAT pool {} deleted in the appliance".format(pool_id))

    def get_pool_id_by_pool_name(self, sp=None, pool_name=""):
        '''
        This method is used to get pool ID using pool name
        return pool id
        '''
        data_pool = applianceGetBySp(RestURL.NAT_POOL_POST, sp)
        for pool_id in data_pool:
            if data_pool[pool_id]['name'] == pool_name:
                return pool_id
