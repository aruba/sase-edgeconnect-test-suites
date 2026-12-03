import time

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

class SystemVrfAclGroupTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a VRF template for ACL group testcases

    author: mchavda
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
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
        self.flow_src_ip4 = self.drive_data['flow_src_ip'][3]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.flow_dst_ip3 = self.drive_data['flow_dst_ip'][2]
        self.flow_dst_ip4 = self.drive_data['flow_dst_ip'][3]
        self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        self.dnat_dest_ip3 = self.drive_data["dnat_dest_ip"][2]
        self.dnat_dest_ip4 = self.drive_data["dnat_dest_ip"][3]
        self.BIO1 = self.drive_data["BIO"][0]
        self.BIO2 = self.drive_data["BIO"][1]
        self.BIO3 = self.drive_data["BIO"][2]
        self.BIO4 = self.drive_data["BIO"][3]
        self.ports = self.drive_data['ports']
        self.dnat_rule_id = self.drive_data['dnat_rule_id']
        self.snat_ip = self.drive_data['snat_ip']
        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        self.tgs_name = [self.traffic_src1, self.traffic_src2, self.traffic_dst1, self.traffic_dst2]
        # self.tgs_name = [self.traffic_src1, self.traffic_src2, self.traffic_src3, self.traffic_src4,
        #                 self.traffic_dst1, self.traffic_dst2, self.traffic_dst3, self.traffic_dst4]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_ip1 = self.tb_params['tga1-eth1']
        self.src_sess2 = self.tgs[1]['tgsess']
        self.all_src_sess.append(self.src_sess2)
        self.src_ip2 = self.tb_params['tga2-eth1']
        self.dst_sess1 = self.tgs[2]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip1 = self.tb_params['tgb1-eth1']
        self.dst_sess2 = self.tgs[3]['tgsess']
        self.all_dst_sess.append(self.dst_sess2)
        self.dst_ip2 = self.tb_params['tgb2-eth1']
        self.traffic_src_sess = self.src_sess1
        self.traffic_dst_sess = self.dst_sess1

        self.nepk1 = self.gmsrest.getAppliancesNepk(self.sp1['name'])
        self.nepk2 = self.gmsrest.getAppliancesNepk(self.sp2['name'])
        self.nepks = [self.nepk1, self.nepk2]

        self.wan_labels_id = self.get_label_id()
        self.MPLS1 = self.wan_labels_id[self.drive_data['all_wan_labels'][0]]
        self.INET1 = self.wan_labels_id[self.drive_data['all_wan_labels'][2]]

        self.ol_ecva_tunnel = self.drive_data['ol_tunnel'][0]
        self.ol_ecvb_tunnel = self.drive_data['ol_tunnel'][1]
        self.ul_ecva_mpls_tunnel = self.drive_data['ul_tunnel'][0]
        self.ul_ecva_inet_tunnel = self.drive_data['ul_tunnel'][1]
        self.ul_ecvb_mpls_tunnel = self.drive_data['ul_tunnel'][2]
        self.ul_ecvb_inet_tunnel = self.drive_data['ul_tunnel'][3]
        self.ps_mpls_tunnel = self.drive_data['ps_tunnel'][0]
        self.ps_inet_tunnel = self.drive_data['ps_tunnel'][1]
        self.ag_name = self.drive_data['address_group'][0]
        self.ag_name1 = self.drive_data['address_group'][1]
        self.ag_name2 = self.drive_data['address_group'][2]
        self.ag_name3 = self.drive_data['address_group'][3]
        self.ag_name4 = self.drive_data['address_group'][4]
        self.ag_name5 = self.drive_data['address_group'][5]
        self.ag_name6 = self.drive_data['address_group'][6]
        self.ag_name7 = self.drive_data['address_group'][7]
        self.ag_name8 = self.drive_data['address_group'][8]
        self.ag_name9 = self.drive_data['address_group'][9]
        self.ag_name10 = self.drive_data['address_group'][10]
        self.ag_name11 = self.drive_data['address_group'][11]
        self.ag_name12 = self.drive_data['address_group'][12]
        self.sg_name = self.drive_data['service_group'][0]
        self.sg_name1 = self.drive_data['service_group'][1]
        self.sg_name2 = self.drive_data['service_group'][2]
        self.sg_name3 = self.drive_data['service_group'][3]
        self.sg_name4 = self.drive_data['service_group'][4]
        self.sg_name5 = self.drive_data['service_group'][5]
        self.sg_name6 = self.drive_data['service_group'][6]
        self.sg_name7 = self.drive_data['service_group'][7]
        self.sg_name8 = self.drive_data['service_group'][8]
        self.sg_name9 = self.drive_data['service_group'][9]
        self.sg_name10 = self.drive_data['service_group'][10]
        self.sg_name11 = self.drive_data['service_group'][11]
        self.sg_name12 = self.drive_data['service_group'][12]
        self.protocol_icmp = self.drive_data['protocol'][0]
        self.protocol_tcp = self.drive_data['protocol'][1]
        self.protocol_udp = self.drive_data['protocol'][2]

        self.qos_default = 1
        self.qos_real_time = 2
        self.qos_interactive = 3
        self.qos_best_effort = 4

        self.src_add_grp = self.drive_data["src_add_grp"][0]
        self.dst_add_grp = self.drive_data["dst_add_grp"][0]
        self.dst_add_grp1 = self.drive_data["dst_add_grp"][1]
        self.acl_name = self.drive_data["acl_name"][0]  # 'ACL1'
        self.def_acl_prio = self.drive_data["def_acl_prio"][0]  # "1000"
        self.acl_prio51 = self.drive_data["acl_prio"][0]  # 51
        self.acl_prio61 = self.drive_data["acl_prio"][1]  # 61
        self.def_route_map_prio = self.drive_data["def_route_map_prio"][0]  # 20001
        self.route_map_prio = self.drive_data["route_map_prio"][0]  # 1111
        self.map_name = self.drive_data["map_name"][0]
        self.qos_prio = self.drive_data["qos_prio"][0]
        self.def_qos_prio = self.drive_data["def_qos_prio"][0]

        self.ports = self.drive_data['ports']
        self.src_ip = self.src_ip1
        self.dst_ip = self.dst_ip1
        self.flow_dst_domain = self.drive_data['flow_dst_domain'][0]

        self.icmp_types = self.drive_data['icmp_types']
        self.icmp_type_range = self.drive_data['icmp_type_range']
        self.icmp_request = self.icmp_types[8]
        self.icmp_reply = self.icmp_types[0]
        self.icmp_dst_unreach = self.icmp_types[3] #Destination Unreachable
        self.icmp_redirect = self.icmp_types[5] #redirect

        self.tcp_traffic_duration = 500
        self.overlaping_ips = self.drive_data['overlapping_ip']

        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def getNepkId(self, sp):
        if sp['name'].endswith('a'):
            return self.nepk1
        elif sp['name'].endswith('b'):
            return self.nepk2

    def configureAddressGroup(self, name, includedIps=None, excludedIps=None, includedGroups=None):
        """
        Configure address group

        :param name: name of address group. ex: AG1
        :type name: str
        :param includedIps: list of ip address to include. ex: ["<redacted-ip>/24"]
        :type includedIps: list
        :param excludedIps: list of ip address to exclude. ex: ["<redacted-ip>/24"]
        :type excludedIps:list
        :param IncludedGroups: list of address group to include. ex: ["AG1"]
        :type IncludedGroups:list
        """
        self.step.genInfo("Configure address group")
        data = {"name": name,
                "type": "AG",
                "rules":[{"includedIPs": includedIps,
                          "excludedIPs": excludedIps,
                          "includedGroups": includedGroups,
                          "comment":"Added by acl group automation"}]}
        resp = postGmsRestSession(GmsRestURL.GMS_ADDRESS_GROUP_POST, data)
        time.sleep(10)
        return resp

    def getAddressGroup(self, name=None):
        """
        Retrive address group

        :param name: name of address group. ex: AG1
        :type name: str
        """
        self.step.genInfo("Get address group")
        return getGmsRestSession(GmsRestURL.GMS_ADDRESS_GROUP_GET)

    def getAddressGroupMemoryConsumed(self, name=None):
        """
        Retrive address group memory consumed

        :param name: name of address group. ex: AG1
        :type name: str
        """
        self.step.genInfo("Get address group memory consumed")
        return getGmsRestSession(GmsRestURL.GMS_ADDRESS_GROUP_MEMORY_CONSUMED_GET)

    def deleteAddressGroup(self, name=None):
        """
        Delete address group

        :param name: name of address group. ex: AG1
        :type name: str
        """
        self.step.genInfo("Delete address group {}".format(name))
        resp = deleteGmsRestSession(GmsRestURL.GMS_ADDRESS_GROUP_DELETE % name)
        time.sleep(10)
        return resp

    def deleteAllAddressGroup(self):
        """
        Delete all address group

        :param name: name of address group. ex: AG1
        :type name: str
        """
        self.step.genInfo("Delete all address group")
        ags = self.getAddressGroup()
        for ag in ags:
            print((ag['name']))
            self.deleteAddressGroup(ag['name'])

    def verifyAddressGroup(self, name=None):
        """
        Retrive and verify address group

        :param name: name of address group. ex: AG1
        :type name: str
        """
        flag = False
        ag = self.getAddressGroup()
        for i in ag:
            self.step.genInfo(i['name'])
            if i['name'] == name:
                flag = True
                break
        assert_true(flag, "Address group not found")

    def getAclPolicy(self, sp):
        self.step.genInfo("Get acl policy")
        nepk_id = self.getNepkId(sp)
        return getGmsRestSession(GmsRestURL.GMS_ACL_GET % nepk_id)

    def addAclPolicy(self, sp, acl_name=None, priority=None, data=None, permit=True):
        self.step.genInfo("Add acl policy")
        nepk_id = self.getNepkId(sp)
        acl_policies = self.getAclPolicy(sp)
        rule = {}
        for key, val in list(data.items()):
            rule[key] = val
        rule['comment'] = "Added by ACL group automation"
        rule['permit'] = permit
        new_entry = {
                acl_name: {
                    "entry": {
                        priority: rule
                    }
                }
            }
        data1 = {}
        data1["options"] = {"merge": False, "delDependent": True}
        if not acl_policies:
            data1["data"] = new_entry
        else:
            acl_policies.update(new_entry)
            data1["data"] = acl_policies
        resp = postGmsRestSession(GmsRestURL.GMS_ACL_POST % nepk_id, data1)
        time.sleep(10)
        return resp

    def updateAclPolicy(self, sp, acl_name=None, priority=None, data=None):
        self.step.genInfo("Update ACL rule")
        nepk_id = self.getNepkId(sp)
        acl_policies = self.getAclPolicy(sp)
        cur_acl = copy.deepcopy(acl_policies[acl_name]['entry'][priority])
        cur_acl.update(data)
        acl_policies[acl_name]['entry'][priority].update(cur_acl)
        data1 = {}
        data1['data'] = acl_policies
        data1['options'] = {"merge": False, "delDependent": True}
        resp = postGmsRestSession(GmsRestURL.GMS_ACL_POST % nepk_id, data1)
        self.step.genInfo("Updated ACL rule")
        time.sleep(10)
        return resp

    def deleteAclPolicy(self, sp, acl_name):
        self.step.genInfo("Delete acl policy")
        nepk_id = self.getNepkId(sp)
        acl_policies = self.getAclPolicy(sp)
        if acl_name in acl_policies:
            del acl_policies[acl_name]
        data1 = {}
        data1['data'] = acl_policies
        data1['options'] = {"merge": False, "delDependent": True}
        resp = postGmsRestSession(GmsRestURL.GMS_ACL_POST % nepk_id, data1)
        time.sleep(10)
        return resp

    def addRoutePolicy(self, sp, priority=1111, acl_name='ACL1', auto_mod='overlay', down_action='pass-through'):
        self.step.genInfo("Add route policy")
        nepk_id = self.getNepkId(sp)
        cur_maps = getGmsRestSession(GmsRestURL.GMS_ROUTE_POLICY_GET % nepk_id)
        new_rule = copy.deepcopy(cur_maps['data']['map1']['prio']['65535'])
        new_rule['set']['0']['auto_mod'] = '{}'.format(auto_mod)
        new_rule['set']['0']['auto_overlay'] = 1
        new_rule['set']['0']['auto_ena'] = True
        new_rule['set']['0']['passthru_ena'] = False
        new_rule['set']['0']['passthru_shape_ena'] = True
        new_rule['set']['0']['drop_ena'] = False
        new_rule['set']['0']['down_action'] = '{}'.format(down_action)
        new_rule['self'] = priority
        new_rule['gms_marked'] = True
        new_rule['match']['0']['acl'] = '{}'.format(acl_name)
        new_rule['comment'] = 'Added by acl group automation'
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

    def addQoSPolicy(self, sp, priority=None, map_name='map1', acl_name='ACL1', traffic_class=1, lan_qos='trust-lan', wan_qos='trust-lan'):
        self.step.genInfo("Add QoS policy")
        nepk_id = self.getNepkId(sp)
        cur_maps = getGmsRestSession(GmsRestURL.GMS_QOS_POLICY_GET % nepk_id)
        new_rule = copy.deepcopy(cur_maps['data'][map_name]['prio']['65535'])
        new_rule['set']['0']['lan_qos'] = '{}'.format(lan_qos)
        new_rule['set']['0']['wan_qos'] = '{}'.format(wan_qos)
        new_rule['set']['0']['traffic_class'] = traffic_class
        # new_rule['self'] = priority
        new_rule['gms_marked'] = False
        new_rule['match']['0']['acl'] = '{}'.format(acl_name)
        new_rule['comment'] = 'Added by acl group automation'
        cur_maps['data'][map_name]['prio'].update({'{}'.format(priority): new_rule})
        #appliancePostBySp(RestURL.ROUTE_MAPS, cur_maps, sp)
        resp = postGmsRestSession(GmsRestURL.GMS_QOS_POLICY_POST % nepk_id, cur_maps)
        self.step.genInfo("Added QoS policy")
        time.sleep(10)
        return resp

    def updateQoSPolicy(self, sp, priority=None, map_name='map1', match=None, set_val=None):
        self.step.genInfo("Update QoS rule")
        nepk_id = self.getNepkId(sp)
        qos_policies = getGmsRestSession(GmsRestURL.GMS_QOS_POLICY_GET % nepk_id)
        if set_val:
            set_data = copy.deepcopy(qos_policies['data'][map_name]['prio'][str(priority)]['set']['0'])
            set_data.update(set_val)
            qos_policies['data'][map_name]['prio'][str(priority)]['set']['0'] = set_data
        if match:
            match_data = copy.deepcopy(qos_policies['data'][map_name]['prio'][str(priority)]['match']['0'])
            match_data.update(match)
            qos_policies['data'][map_name]['prio'][str(priority)]['match']['0'] = match_data
        resp = postGmsRestSession(GmsRestURL.GMS_QOS_POLICY_POST % nepk_id, qos_policies)
        self.step.genInfo("Updated QoS rule")
        time.sleep(10)
        return resp

    def deleteQoSPolicy(self, sp, priority):
        self.step.genInfo("Delete QoS policy")
        nepk_id = self.getNepkId(sp)
        cur_maps = getGmsRestSession(GmsRestURL.GMS_QOS_POLICY_GET % nepk_id)
        if str(priority) in cur_maps['data']['map1']['prio']:
            del cur_maps['data']['map1']['prio'][str(priority)]
        cur_maps['options'] = {'merge': False, 'templateApply': False, 'activeMap': 'map1'}
        resp = postGmsRestSession(GmsRestURL.GMS_QOS_POLICY_POST % nepk_id, cur_maps)
        self.step.genInfo("Deleted QoS policy")
        time.sleep(10)
        return resp

    def configureServiceGroup(self, name, protocol, includedPorts=[], excludedPorts=[], includedGroups=[],
                              excludedGroups=[], icmpTypes=[]):
        """
        Configure service group

        :param name: name of service group. ex: SG1
        :type name: str
        :param protocol: ip protocol. ex: TCP, UDP, ICMP
        :type protocol: str
        """
        self.step.genInfo("Configure service group")
        rule = dict()
        rule["comment"] = "Added by acl group automation"
        rule["protocol"] = protocol
        rule["includedPorts"] = includedPorts
        rule["excludedPorts"] = excludedPorts
        rule["includedGroups"] = includedGroups
        rule["excludedGroups"] = excludedGroups
        rule["icmpTypes"] = icmpTypes
        data = {"name": name,
                "type": "SG",
                "rules": [rule]}
        resp = postGmsRestSession(GmsRestURL.GMS_SERVICE_GROUP_POST, data)
        time.sleep(10)
        return resp

    def getServiceGroup(self, name=None):
        """
        Retrive service group

        :param name: name of service group. ex: AG1
        :type name: str
        """
        self.step.genInfo("Get service group")
        return getGmsRestSession(GmsRestURL.GMS_SERVICE_GROUP_GET)

    def deleteServiceGroup(self, name=None):
        """
        Retrive service group

        :param name: name of service group. ex: SG1
        :type name: str
        """
        self.step.genInfo("Delete service group {}".format(name))
        resp = deleteGmsRestSession(GmsRestURL.GMS_SERVICE_GROUP_DELETE % name)
        time.sleep(10)
        return resp

    def deleteAllServiceGroup(self, name=None):
        """
        Retrive service group

        :param name: name of service group. ex: SG1
        :type name: str
        """
        self.step.genInfo("Delete all service group")
        sgs = self.getServiceGroup()
        for sg in sgs:
            self.deleteServiceGroup(sg['name'])

    def verifyServiceGroup(self, name=None):
        """
        Retrive and verify service group

        :param name: name of service group. ex: SG1
        :type name: str
        """
        flag = False
        sg = self.getServiceGroup()
        for i in sg:
            self.step.genInfo(i['name'])
            if i['name'] == name:
                flag = True
                break
        assert_true(flag, "Service group not found")

    def setUpOptimizingSaaSServices(self, sps=None, enable=True, rtt_interval=360, ping_interface="wan1"):
        #Enable SaaS optimization enables the appliance to contact Ecorg's Unity Cloud Intelligence Service and download information about SaaS services.
        self.step.genStep('Enable SaaS optimization on both appliances.')
        if sps is None:
            sps = self.sps
        for sp in sps:
            allCloudRes = {}
            allCloudRes['rtt_interval'] = rtt_interval
            allCloudRes['ping_src_intf'] = ping_interface
            allCloudRes['enable'] = enable
            res = appliancePostBySp(RestURL.CLOUD_APPLICATIONS_CONFIG, allCloudRes, sp)
            self.step.genInfo(res)
        self.step.genInfo(allCloudRes)

    def addUserdefinedSaasApplication(self, app_name=None, saasid=None, domain=None, address=None, data=None):
        self.step.genStep("Add the new SaaS application definition in GMS.")
        if app_name is None:
            app_name = self.appName
        if saasid is None:
            saasid = self.saasid
        if domain is None:
            domain = self.domain
        if address is None:
            address = [{"subnet": self.subnet_1, "reachableIp": self.reachableIp_1, "pingMethod": "TCP", "pingPort": 443},
                       {"subnet": self.subnet_112, "reachableIp": self.reachableIp_112, "pingMethod": "TCP", "pingPort": 443}]
        if data is None:
            data = {
                "saasId": saasid,
                "mark": 1,
                "name": app_name,
                "application": app_name,
                "appType": 7,
                "addresses": address,
                "domains": [domain]
            }
        postGmsRestSession(GmsRestURL.APPLICATION_DEFINATION % saasid, data)

    def addSubnet(self, sp=None, data=None, metric=40):
        self.step.genStep("Add subnet under route page")
        if sp is None:
            sp = self.sp2
        if data is None:
            data = {"prefix": {("0.0.0.0/0"): {"nhop": {self.internet_ip: {"interface": {'wan1': {"dir": "ANY", "metric": metric}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, data, sp)
        time.sleep(5)
        routeTable = applianceGetBySp(RestURL.SUBNETS3_CONFIGURED, sp)
        self.step.genInfo(routeTable)

    def deleteGmsUserdefinedSaasApplication(self, saasid=None):
        self.step.genStep("Delete SaaS application definition in GMS.")
        if saasid is None:
            saasid = self.saasid
        try:
            deleteGmsRestSession(GmsRestURL.APPLICATION_DEFINATION % saasid)
        except urllib.error.HTTPError as e:
            self.step.genInfo('HTTPError = ' + str(e.code))
            self.step.genInfo('HTTPError = ' + str(e.reason))

    def delSubnets(self, sp=None, subnets=None):
        self.step.genStep("Delete subnet under route page")
        if sp is None:
            sp = self.allspsessions[1]
        if subnets is None:
            subnets = [('no subnet 0.0.0.0/0 segment Default nexthop %s interface %s') % (self.internet_ip, self.dep_interfaces[1])]
        list(map(lambda x: sp.execute(x), subnets))

    def sendOpensslTraffic(self, tg=None, domain=None):
        self.step.genStep("Start openssl traffic from tga")
        if tg is None:
            tg = self.src_sess1
        if domain is None:
            domain = self.domain_ping
        openssl_data = tg.execute_async("nohup timeout 30 openssl s_client -connect %s:443 > openssl_out_client 2>&1 &" % domain)
        #openssl_data = sp.execute("curl -I -k https://%s &" % domain)
        self.step.genInfo(openssl_data)
        time.sleep(5)

    def sendTraffic(self, src=None, dst=None, tcp_ports=[], udp_ports=[], ping=True, tcp=False, udp=False,
                    src_ip=None, dst_ip=None, src_port=None, dst_port=None, src_sess=None, dst_sess=None,
                    hping=False, icmp_type=8, ping_count=10, hping_protoco=-1, hping_add=''):
        """
        Send icmp, tcp, udp traffic
        """
        if tcp:
            if src_port:
                if src_sess is None:
                    src_sess = self.traffic_src_sess
                if dst_sess is None:
                    dst_sess = self.traffic_dst_sess
                r = ['iperf_out_client', 'iperf_out_server']
                self.step.genInfo("Send tcp traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, dst_port))
                self.step.genInfo("nohup iperf -s -p %s > %s 2>&1 &" % (dst_port, r[1]))
                dst_sess.execute("nohup iperf -s -p %s > %s 2>&1 &" % (dst_port, r[1]))
                time.sleep(1)
                self.step.genInfo("nohup iperf -c %s -p %s -t %s -B %s:%s > %s 2>&1 &" % (
                    dst_ip, dst_port, str(self.tcp_traffic_duration), src_ip, src_port, r[0]))
                src_sess.execute("nohup iperf -c %s -p %s -t %s -B %s:%s > %s 2>&1 &" % (
                    dst_ip, dst_port, str(self.tcp_traffic_duration), src_ip, src_port, r[0]))
            else:
                self.sendallTraffic(src=src, dst=dst, ping=False, tcp_ports=tcp_ports, udp_ports=[])
        if udp:
            self.sendallTraffic(src=src, dst=dst, ping=False, tcp_ports=[], udp_ports=udp_ports)
        if hping:
            if src_sess is None:
                src_sess = self.traffic_src_sess
            r = ['iperf_out_client', 'iperf_out_server']
            self.step.genInfo("nohup hping3 -c {} -V {} -C {} {} {} > {} 2>&1 &".format(
                ping_count, hping_protoco, icmp_type, dst, hping_add, r[1]))
            # -V verbos, -1 ICMP pakcet, -C icmp type(default-8), -c No of Packets
            src_sess.execute("nohup hping3 -c {} -V {} -C {} {} {} > {} 2>&1 &".format(
                ping_count, hping_protoco, icmp_type, dst, hping_add, r[1]))
        if ping:
            self.sendallTraffic(src=src, dst=dst, ping=ping)
        # if '0' in self.ports:
        #     self.step.genStep("Send ping traffic, src: %s, dst: %s." % (self.src_ip, self.dst_ip))
        #     self.src_sess.execute("nohup ping %s > /dev/null &" % self.dst_ip)
        # self.step.genStep("Send udp traffic, src: %s, dst: %s, port: %s." % (self.src_ip, self.dst_ip, self.ports[-1]))
        # self.dst_sess.execute("nohup iperf -s -p %s -u > /dev/null &" % self.ports[-1])
        # self.src_sess.execute("nohup iperf -c %s -p %s -u -t 600 > /dev/null &" % (self.dst_ip, self.ports[-1]))
        # self.step.genStep("Send tcp traffic, src: %s, dst: %s, port: %s." % (self.src_ip, self.dst_ip, self.ports[-2]))
        # self.dst_sess.execute("nohup iperf -s -p %s > /dev/null &" % self.ports[-2])
        # self.src_sess.execute("nohup iperf -c %s -p %s -t 600 > /dev/null &" % (self.dst_ip, self.ports[-2]))
        # self.step.genStep("Send tcp traffic, src: %s, dst: %s, port: %s." % (self.src_ip, self.dst_ip, self.ports[-3]))
        # self.dst_sess.execute("nohup iperf -s -p %s > /dev/null &" % self.ports[-3])
        # self.src_sess.execute("nohup iperf -c %s -p %s -t 600 > /dev/null &" % (self.dst_ip, self.ports[-3]))
        # self.step.genInfo("Sleep %s seconds." % self.flow_sleep)
        # time.sleep(self.flow_sleep)

    def deleteSecurityPolicy_vrf(self, policy=None, src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default", action="allow", acl="", priority='20000', logging="disable", logging_priority="0", rule='enable'):
        self.step.genStep("Deleting Security policy rule from vrf %s zone %s to vrf %s zone %s" % (src_segment, src_zone, dst_segment, dst_zone))
        if policy is None:
            src_zone_id = self. get_zone_id_vrf(segment_name=src_segment, zone_name=src_zone)
            dst_zone_id = self.get_zone_id_vrf(segment_name=dst_segment, zone_name=dst_zone)
            from_to = str(src_zone_id) + "_" + str(dst_zone_id)
            policy_data = {
                          "data": {
                            "map1": {
                              from_to: {
                                "prio": {
                                  "65535": {
                                    "match": {},
                                    "misc": {'rule': 'enable', 'logging': 'disable', 'logging_priority': 0},
                                    "comment": "",
                                    "gms_marked": True,
                                    "set": {'action': 'deny'}
                                  }
                                }
                              }
                            }
                          },
                          "settings": {"map1": {"logging": {"imp_fw_drop": "2"}}},
                          "options": {"merge": False, "templateApply": False}
                        }
        else:
            if policy.lower() == 'default':
                policy_data = {"data": {"map1": {}}, "settings": {"map1": {"logging": {"imp_fw_drop": 2}}}, "options": {"merge": False, "templateApply": False}}
            else:
                policy_data = policy
        src_seg_id = self.get_segment_id(segment=src_segment)
        dst_seg_id = self.get_segment_id(segment=dst_segment)
        map = str(src_seg_id) + "_" + str(dst_seg_id)
        tail_url = GmsRestURL.VRF_SECURITY_POLICY_MAP % map
        postGmsRestSession(tail_url, policy_data)
        time.sleep(60)  # waiting for security policy setting to get push to all appliances from orchestrator
        self.step.genInfo("Security policy rule deleted from vrf %s zone %s to vrf %s zone %s" % (src_segment, src_zone, dst_segment, dst_zone))

    def tunnel_setting_ipsec_udp(self):
        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec_udp")
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        if manager_data['settings'] == {}:
            self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec_udp")
            manager_data['enable'] = False
            manager_data['overwriteExistingTunnels'] = True
            manager_data['tunnelMode'] = "ipsec"
            manager_data['settings'] = {}
            setting = {
                "jitter": 0,
                "autoMtu": True,
                "dpdDelay": 300,
                "udpFlows": 256,
                "pfsgroup": "14",
                "lifetime": 360,
                "ipsecAntiReplayWindow": "1024",
                "udpDestinationPort": 4163,
                "ikeAuthenticationAlgorithm": "sha1",
                "dpdRetry": 5,
                "latency": 0,
                "selectedFastfail": 1,
                "autoMaxBandwidthEnabled": True,
                "authenticationAlgorithm": "sha1",
                "idStr": "",
                "dhgroup": "14",
                "fastfailWaitRtt": 5,
                "lossVal": 0,
                "dscp": "be",
                "selectedFec": "disable",
                "pfs": True,
                "ikeEncryptionAlgorithm": "default",
                "fecMinRatio": 0,
                "idType": "address",
                "lifebytes": 0,
                "admin": "up",
                "encryptionAlgorithm": "",
                "fecMaxRatio": 10,
                "mtu": 1600,
                "exchangeMode": "main",
                "mode": "ipsec_udp",
                "ikeLifetime": 360,
                "retryCount": 30,
                "fastfailWaitBase": 150,
                "reorderWait": 100
            }
            for i in range(1, 4):
                manager_data['settings'][str(i)] = setting
            ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
            manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['enable'] = True
        manager_data["overwriteExistingTunnels"] = True
        manager_data['settings']['1']['mode'] = "ipsec_udp"
        manager_data['settings']['2']['mode'] = "ipsec_udp"
        manager_data['settings']['3']['mode'] = "ipsec_udp"
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.after()
            self.deleteAllAddressGroup()
            self.deleteAllServiceGroup()
            self.gmsrest.removeApplyOverlay()
            self.step.genInfo(self.getAclPolicy(self.sp1))
            self.step.genInfo(self.getAclPolicy(self.sp1))
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
