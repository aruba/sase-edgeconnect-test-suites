import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.appliancerestsession import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaTemp

# class SystemVxoaTe1011Temp(object, SystemVxoaTemp, FlowsHelpers):
class SystemVxoaTe1011Temp(SystemVxoaTemp, FlowsHelpers):

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # flows
        self.flowscli = FlowsCli()
        # VXs
        self.sp_name = ['autovrfhp-ecva', 'autovrfhp-ecvb', 'autovrfhp-ecvc', 'autovrfhp-ecvd']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tgs_name = ['autovrfhp-tga1', 'autovrfhp-tgb1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.step.genStep("login to wanem")
        self.wanem_session = createWanemCliSession()
        # vxa wan0
        self.spa_wan0 = self.tb_para['ecva-wan0-ip']
        # vxa lan0
        self.spa_lan0 = self.tb_para['ecva-lan0-ip']
        # vxa wan0
        self.spb_wan0 = self.tb_para['ecvb-wan0-ip']
        # vxa lan0
        self.spb_lan0 = self.tb_para['ecvb-lan0-ip']
        # vxc wan0
        self.spc_wan0 = self.tb_para['ecvc-wan0-ip']
        # tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a2c', self.spa_wan0, self.spc_wan0, 0],
            ['b2c', self.spb_wan0, self.spc_wan0, 1],
            ['c2a', self.spc_wan0, self.spa_wan0, 2],
            ['c2b', self.spc_wan0, self.spb_wan0, 2]
        ]
        self.bonding_policy = 1
        # self.overlay_name = "hairpin_vrf"
        self.BIO1 = self.drive_data["BIO"][0]
        self.overlay = "Overlay" + "_" + self.BIO1
        self.bonding_policy_map = {"1": "High availability",
                                   "2": "High quality",
                                   "3": "High throughput",
                                   "4": "High efficiency"}
        self.gmsrest = GmsRest()
        #
        self.spoke_ip = self.sps[0]['mgmt_addr']
        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.spoke_ip:
                self.spoke_nepk = app['nePk']
        logger.info(self.spoke_nepk)

        logger.info(self.sps[1])
        self.spoke2_ip = self.sps[1]['mgmt_addr']
        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.spoke2_ip:
                self.spoke2_nepk = app['nePk']
        logger.info(self.spoke2_nepk)

        logger.info(self.sps[2])
        self.hub_ip = self.sps[2]['mgmt_addr']
        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.hub_ip:
                self.hub_nepk = app['nePk']
        logger.info(self.hub_nepk)

        logger.info(self.sps[3])
        self.hub2_ip = self.sps[3]['mgmt_addr']
        for app in getGmsRestSession(GmsRestURL.APPLIANCE):
            if app['ip'] == self.hub2_ip:
                self.hub2_nepk = app['nePk']
        logger.info(self.hub2_nepk)
        self.all_segments = self.drive_data['all_segments']
        # tunnels count
        self.tunnels_count = [1,1,2]
        # default port testing
        self.ports = [['0'],['2153'],['5001']]
        # expected flow go through tunnel
        self.exp_flows = [0,1]
        # sometime outbound tunnel is 'None' for iperf return
        self.exp_tn = ['to_autovrfhp-ecvb_hairpin_vrf', 'to_autovrfhp-ecva_hairpin_vrf', 'None']
        #
        self.regions = self.drive_data['regions']
        self.base_vrfs = ["Default", "Default", "Default", "Default", "Default", "Default", "Default", "Default",
                          "Default", "Default"]
        self.base_zones = ["Default", "Default", "Default", "Default", "Default", "Default", "Default", "Default",
                           "Default", "Default"]
        self.all_segments = self.drive_data['all_segments']
        self.dep_labels = self.drive_data['dep_labels']
        self.dep_fwmodes = self.drive_data['dep_fwmodes']
        self.default_list = ["Default", "Default"]
        self.all_lan_labels = self.drive_data['all_lan_labels']
        self.lan0_subiface_ip = self.drive_data['lan0_subiface_ip']
        self.lan0_vlan = self.drive_data['lan0_vlan']
        self.lan0_sub_int_nw = self.drive_data['lan0_sub_int_nw']
        self.eth1_subiface_ip = self.drive_data['eth1_subiface_ip']
        self.appA_lan_ifaces = self.drive_data['appA_lan_interfaces']
        self.appB_lan_ifaces = self.drive_data['appB_lan_interfaces']
        self.dep_vrfs = self.drive_data['dep_vrfs']
        self.dep_zones = self.drive_data['dep_zones']
        self.dep_interfaces = self.drive_data['dep_interfaces']
        self.regions = self.drive_data['regions']
        self.fw_zones = self.drive_data['fw_zones']
        self.internet_gatewayip = self.drive_data['internet_gatewayip']
        self.internet_dnsip = self.drive_data['internet_dnsip']
        self.new_lan_labels = self.drive_data['new_lan_labels']
        self.supernet = self.drive_data['supernet'][0]
        self.exp_tunnel_count = int(self.drive_data['exp_tunnel_count'][0])
        self.wanem_ifaces = self.drive_data['wanem_ifaces']
        self.appA_params = {
            "appliance":self.sps[0],
           # "lan0":[
            self.appA_lan_ifaces[0]:[
                {
                "vrf":self.default_list[0],
                "zone": self.default_list[0],
                "label": self.all_lan_labels[0],
                "ip": self.lan0_subiface_ip[0],   # spa lan0 sub ifcae ip
                "vlan": self.lan0_vlan[0]
            }]
        }
        self.appB_params = {
            "appliance": self.sps[1],
            # "lan0":[
            self.appB_lan_ifaces[0]: [
                {
                    "vrf": self.default_list[0],
                    "zone": self.default_list[0],
                    "label": self.all_lan_labels[0],
                    "ip": self.lan0_subiface_ip[1],  ## spb lan0 sub ifcae ip
                    "vlan": self.lan0_vlan[0]
                }]
        }
        #####
        BIOdetail = {'name': self.BIO1,
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % self.overlay}}
        self.step.genStep("Creating overlays")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.ol_id = self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")
        self.step.genStep('Apply the overlay.')
        self.applyBIO(BIO=self.BIO1, sps=self.sps)
        self.step.genStep('Sleep 60 seconds.')
        time.sleep(60)
        self.addStaticRoutesOnSp(sp=self.sps[0], segment="Default", prefixes=[self.supernet], nexthop=self.tb_para['tga2-eth1'],
                                 interface="lan1", metric=50,
                                 dir="FROM_LAN")
        time.sleep(10)

        self.step.genStep("Change Overlay Manager Settings tunnel to ipsec udp")
        data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        for i, info in enumerate(data["settings"]):
            data["settings"][info]["mode"] = "ipsec_udp"
        res = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, data)
        self.step.genInfo("Overlay Manager Settings tunnel to ipsec udp: %s" % res)

        self.init()

        self.sys_mode = [getSystemMode(x) for x in self.spsessions]
        self.beyond8341 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0378')))
        self.vxoa_version = getApplianceVersion(self.spsessions[0], "first_3d_int")

    def configSubnetSharing(self, status='enable'):
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Enable 'Use shared subnet information' on %s" % self.sp_name[num])
            configSubnetsSharing(sess, status)
            configLocalSubnetsSharing(sess, status)

    def systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
            sess.execute("write memory")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def removeExistRoutePolicies(self):
        self.step.genStep('Remove original route policies')
        for sp, sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)

    def configTunnels(self):
        # Delete all exist tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        time.sleep(20)
        # Create new ones
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active

        for num,sess in enumerate(self.spsessions):
            exp_count = self.tunnels_count[num]
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_count, self.sp_name[num]))
            count = 0
            for j in range(30):
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - Active")
                count2 = response.count("passThrough_")
                count = count1 - count2
                self.step.genInfo("%s tunnels are created and up/active except passThrough tunnels.." % count)
                if count == exp_count:
                    break
                time.sleep(10)
            assert_equal(count, exp_count)

    def confgiHairPin(self, sess, status='enable'):
        self.step.genStep("%s Hair-pin option" % status)
        sess.execute("system int-hairpin %s" % status)
        output=sess.execute("show system")
        for line in output.splitlines():
            if (re.search(r"Internal hairpin Enabled", line)):
                m=re.findall("Internal hairpin Enabled:\\t\\t([a-z]+)", line)
                if (m[0] == "yes"):
                    logger.info("Internal Hairpin is Enabled on Hub")
                else:
                    logger.info("Internal Hairpin is disabled on Hub")


    def verifyExternalHairpin(self, sp):
        applianceCliToShell(self.spsessions[sp])
        cmd = "tcpdump -i lan0 host %s and host %s -c 4" % (self.dp_ip[0], self.dp_ip[1])
        logs = self.spsessions[sp].execute(cmd)
        time.sleep(15)
        self.spsessions[sp].execute("killall tcpdump")
        self.step.genInfo(logs)
        assert_true(self.dp_ip[0] in logs)
        assert_true(self.dp_ip[1] in logs)
        applianceShellToCli(self.spsessions[sp])

    def enableRegionalRouting(self, enable=True):
        self.step.genStep("%s Regional Routing on GMS." % ('Enable' if enable else 'Disable'))
        overlay_manager_settings = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        overlay_manager_settings['enableInterRegionRouting'] = enable
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_manager_settings)

    def removeRegions(self):
        self.step.genStep("Remove regions: %s." % self.regions)
        rest_data = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for region in self.regions:
            for data in rest_data:
                if region == data['regionName']:
                    self.step.genStep("Remove region: %s." % region)
                    deleteGmsRestSession(GmsRestURL.REGIONS_NAME + "/" + str(data['regionId']))

    def addRegions(self):
        self.step.genStep("Add regions %s." % self.regions)
        for region in self.regions:
            postGmsRestSession(GmsRestURL.REGIONS_NAME, {"regionName": region})

    def configOverlay(self, data=""):
        self.createBIO_vrf(BIOdetail=self.bio_detail)
        self.applyBIO(BIO=self.bio_detail['name'])
        self.step.genStep("Verify overlay(count:3)/underlay(count:6) tunnels are applied on hub by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)

    def unassignRegions(self):
        sp_region = {}
        self.step.genStep("Unassign regions to appliances.")
        for nepk in [self.spoke_nepk, self.spoke2_nepk, self.hub_nepk, self.hub2_nepk]:
            sp_region[nepk] = 0
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)

    def assignRegions(self):
        self.step.genStep("Assign Regions to appliances.")
        sp_region = {}
        region_id = []
        regions_rest = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for region in self.regions:
            for data in regions_rest:
                if region == data['regionName']:
                    region_id.append(data['regionId'])
        for nepk in [self.spoke_nepk, self.spoke2_nepk, self.hub_nepk]:
            sp_region[nepk] = region_id[0]
        for nepk in [self.hub2_nepk]:
            sp_region[nepk] = region_id[1]
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)

    def flowReset(self):
        self.spsessions[0].execute('active-flows reset-all')
        self.spsessions[1].execute('active-flows reset-all')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[3].execute('active-flows reset-all')

    def create_label(self, type="wan", name=None, active=True):
        self.step.genStep("Creating label %s." % name)
        labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        label_ids =[]
        for label_type, label_details in list(labels.items()):
            if label_type == type:
                for label_id, detail in list(label_details.items()):
                    label_ids.append(label_id)
                    if detail['name'] == name:
                        self.step.genInfo("Label already exist. will not create any label")
                        return True
        label_ids.sort()
        curr_max_label_id = label_ids[-1]
        next_label_id = int(curr_max_label_id) + 1
        labels[type][next_label_id] = {"name": name, "topology": 0, "active": active}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, labels)
        time.sleep(60) # waiting for labels to get pushed to appliances
        self.step.genInfo("Label %s created." % name)

    def get_label_id(self, label_names=[], int_type="wan"):
        self.step.genInfo("Getting Interface label ids from orchestrator")
        if int_type == "wan":
            labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_WAN)
        if int_type == "lan":
            labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS_LAN)
        label_name_id={}
        label_ids = []
        if not label_names:
            for l_id, val in list(labels.items()):
                label_name_id[val['name']] = l_id
            return label_name_id
        elif label_names != ['']:
            for label in label_names:
                for l_id, val in list(labels.items()):
                    if val['name'] == label:
                        label_ids.append(l_id)
                        break
            self.step.genInfo(str(label_names))
            assert len(label_ids) == len(label_names), "Some labels are not present in orchestrator"
            return label_ids

    def addSecurityPolicy_vrf(self, policy=None, src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default", action="allow", acl="", priority='20000', logging="disable", logging_priority="0", rule='enable', default_action="deny", default_rule='enable'):
        self.step.genStep("Adding Security policy rule from vrf %s zone %s to vrf %s zone %s" % (src_segment, src_zone, dst_segment, dst_zone))
        if policy is None:
            src_zone_id = self. get_zone_id_vrf(segment_name=src_segment, zone_name=src_zone)
            dst_zone_id = self.get_zone_id_vrf(segment_name=dst_segment, zone_name=dst_zone)
            from_to = str(src_zone_id) + "_" + str(dst_zone_id)
            policy_data = {
                          "data": {
                            "map1": {
                              from_to: {
                                "prio": {
                                  priority: {
                                    "match": {'acl': acl},
                                    "misc": {'rule': rule, 'logging': logging, 'logging_priority': logging_priority},
                                    "comment": "",
                                    "gms_marked": True,
                                    "set": {'action': action}
                                  },
                                  "65535": {
                                    "match": {},
                                    "misc": {'rule': default_rule, 'logging': 'disable', 'logging_priority': 0},
                                    "comment": "",
                                    "gms_marked": True,
                                    "set": {'action': default_action}
                                  }
                                }
                              }
                            }
                          },
                          "settings": {
                            "map1": {
                              "logging": {
                                "imp_fw_drop": "2"
                              }
                            }
                          },
                          "options": {
                            "merge": False,
                            "templateApply": False
                          }
                        }
        src_seg_id = self.get_segment_id(segment=src_segment)
        dst_seg_id = self.get_segment_id(segment=dst_segment)
        map = str(src_seg_id) + "_" + str(dst_seg_id)
        tail_url = GmsRestURL.VRF_SECURITY_POLICY_MAP % map
        postGmsRestSession(tail_url, policy_data)
        time.sleep(60)  # waiting for security policy setting to get push to all appliances from orchestrator
        self.step.genInfo("Security policy rule added from vrf %s zone %s to vrf %s zone %s" % (src_segment, src_zone, dst_segment, dst_zone))

    def addStaticRoutesOnSp(self, sp, segment="Default", prefixes=[], nexthop=("0.0.0.0"), interface="default", metric=50, dir="ANY", comment=''):
        self.step.genStep("Adding routes %s on the %s segment on the appliance %s." % (prefixes, segment, sp['name']))
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, sp)
        if not rest_data:
            rest_data['prefix'] = {}
        for prefix in prefixes:
            data = {
                    "self": prefix,
                    "nhop": {
                        nexthop: {
                            "interface": {
                                interface: {
                                    "comment": comment,
                                    "metric": metric,
                                    "dir": dir,
                                    "gms_marked": False
                                }
                            }
                        }
                    }
                }
            rest_data['prefix'][prefix] = data
        appliancePostBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, rest_data, sp)

    def removeStaticRoutesOnSp(self, sp, segment="Default", prefixes=[]):
        segment_id = self.get_segment_id(segment)
        rest_data = applianceGetBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, sp)
        if rest_data:
            self.step.genStep("Removing the routes %s on the %s segment on the appliance %s." % (prefixes, segment, sp['name']))
            for prefix in prefixes:
                rest_data['prefix'].pop(prefix, None)
            appliancePostBySp(RestURL.VRF_SUBNETS3_CONFIGURED % segment_id, rest_data, sp)
        else:
            self.step.genInfo('No routes present')

    def get_segment_id(self, segment='Default'):
        segments = self.get_segments(detail=True)
        for seg in segments:
            if seg['name'] == segment:
                return seg['id']

    def get_segments(self, detail=True):
        self.step.genInfo("Fetching existing segments ")
        segments = getGmsRestSession(GmsRestURL.VRF_SEGMENTS)
        if detail is True:
            return list(segments.values())
        else:  # Return only segment ids
            return list(segments.keys())

    def waitAndVerifyFlows(self, sp=0, ps=0, exp_tn='', wan_routing='', sec_action='', priority_in_map=0, expected=0, overlay='', wait_time=0):
        self.step.genInfo('Sleep %d seconds for flow status to be changed from nexthop_ to tunnel' % wait_time)
        wait_time = 30 if (0 < self.vxoa_version <= 816) else wait_time
        time.sleep(wait_time)
        self.flowReset()
        self.step.genStep('Check and verify flows on %s' % self.sp_name[sp])
        ret = self.flowscli.verifyFlowsCount(spsession=self.spsessions[sp],
                                             expected=expected,
                                             ports=self.ports[ps],
                                             src_ip=self.tb_para['tga1-eth1'],
                                             dst_ip=self.tb_para['tgb1-eth1']
                                             )
        assert_true(ret)
        self.step.genInfo("Flow:%s" % (self.flowscli.flows['Flows'][0]))
        assert_true(self.flowscli.flows['Flows'][0]['SVRF'] in "Default", "Source vrf is correct")
        assert_true(self.flowscli.flows['Flows'][0]['DVRF'] in "Default", "Destination vrf is correct")
        ##### Check flows
        assert_true(self.verifyFlowsCount(expected, src_ip=self.tb_para['tga1-eth1'], dst_ip=self.tb_para['tgb1-eth1'], ports=self.ports[ps][0], sp=self.sps[sp]))
        act_details = self.getFlowDetailRest(src_ip=self.tb_para['tga1-eth1'], dst_ip=self.tb_para['tgb1-eth1'], port=self.ports[ps][0], sp=self.sps[sp])
        act_details_general = act_details['General']
        expected_rx_action = exp_tn
        actual_rx_action = act_details_general['Route']['Rx Action']
        self.step.genInfo("Expected Rx Action:%s, Actual Rx Action: %s" % (expected_rx_action, actual_rx_action))
        assert_equal(expected_rx_action, actual_rx_action)
        expected_wan_routing = wan_routing
        actual_wan_routing = act_details_general['Route']['WAN routing']
        self.step.genInfo("Expected WAN routing:%s, Actual WAN routing:%s" % (expected_wan_routing, actual_wan_routing))
        assert_equal(expected_wan_routing,actual_wan_routing)
        expected_sec_action = sec_action
        actual_sec_action = act_details_general['Security']['Action']
        self.step.genInfo("Expected Security Action:%s, Actual Action:%s" % (expected_sec_action, actual_sec_action))
        assert_equal(expected_sec_action,actual_sec_action)
        expected_priority_in_map = priority_in_map
        # sec_key = 'Priority in Map' if "Priority in Map" in act_details_general['Security'] else 'Priority in Map (ACL)'
        # act_details_general['Security'][sec_key] = re.sub(r"\s.*\)", "", act_details_general['Security'][sec_key])
        # actual_priority_in_map = act_details_general['Security'][sec_key]
        # self.step.genInfo("Expected priority_in_map:%s, Actual priority_in_map:%s" % (expected_priority_in_map, actual_priority_in_map))
        # assert_true(str(expected_priority_in_map) in actual_priority_in_map, "Check for the priority_in_map")
        expected_overlay=overlay
        actual_overlay = act_details_general['Route']['Overlay']
        self.step.genInfo("Expected Overlay:%s Actual Overlay:%s" % (expected_overlay,actual_overlay))
        assert_equal(expected_overlay,actual_overlay)

    def SystemVxoaTe1011Temp(self):
        pass

    def tearDown(self):
        self.step.genStep("Remove and Deleting overlays")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.step.genStep('Sleep 60 seconds.')
        time.sleep(60)
        self.removeStaticRoutesOnSp(sp=self.sps[0], segment="Default", prefixes=[self.supernet])
