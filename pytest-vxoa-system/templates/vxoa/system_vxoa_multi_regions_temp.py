from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


class SystemVxoaMultiRegionsTemp(object):
    """
    Steps of this template:


    author: yizhang
    """
    ECVA1_NEPK = None
    ECVA2_NEPK = None
    ECVA3_NEPK = None
    ECVA4_NEPK = None
    ECVB1_NEPK = None
    ECVB2_NEPK = None
    ECVB3_NEPK = None
    ECVC1_NEPK = None
    ECVC2_NEPK = None
    ECVC3_NEPK = None

    ECVA1_NAME = None
    ECVA2_NAME = None
    ECVA3_NAME = None
    ECVA4_NAME = None
    ECVB1_NAME = None
    ECVB2_NAME = None
    ECVB3_NAME = None
    ECVC1_NAME = None
    ECVC2_NAME = None
    ECVC3_NAME = None

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.gms_rest = GmsRest()
        self.tun_cli = TunnelsCli()
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tg_names = []
        self.sp_names = []
        self.sps = []
        self.spsessions = []
        self.ol = None
        self.ol_name = self.drive_data['overlay'][0]
        self.regions = self.drive_data['regions']
        self.static_routes = self.drive_data['static_routes']
        self.getApplianceIDs()
        self.ecva1_nepk = SystemVxoaMultiRegionsTemp.ECVA1_NEPK
        self.ecva2_nepk = SystemVxoaMultiRegionsTemp.ECVA2_NEPK
        self.ecva3_nepk = SystemVxoaMultiRegionsTemp.ECVA3_NEPK
        self.ecvc1_nepk = SystemVxoaMultiRegionsTemp.ECVC1_NEPK
        self.ecvc2_nepk = SystemVxoaMultiRegionsTemp.ECVC2_NEPK
        self.ecvc3_nepk = SystemVxoaMultiRegionsTemp.ECVC3_NEPK
        self.ecva1_name = SystemVxoaMultiRegionsTemp.ECVA1_NAME
        self.ecva2_name = SystemVxoaMultiRegionsTemp.ECVA2_NAME
        self.ecva3_name = SystemVxoaMultiRegionsTemp.ECVA3_NAME
        self.ecvc1_name = SystemVxoaMultiRegionsTemp.ECVC1_NAME
        self.ecvc2_name = SystemVxoaMultiRegionsTemp.ECVC2_NAME
        self.ecvc3_name = SystemVxoaMultiRegionsTemp.ECVC3_NAME
        self.ol_regional_hub_spoke = {'name': self.ol_name,
                                      'topology': {"topologyType": 2, "useRegions": True},
                                      'wanPorts': {"primary": ['1'], "backup": []},
                                      'match': {'interfaceLabel': '4'}}
        self.ol_regional_mesh = {'name': self.ol_name,
                                 'topology': {"topologyType": 1, "useRegions": True},
                                 'wanPorts': {"primary": ['1'], "backup": []},
                                 'match': {'interfaceLabel': '4'}}
        self.ol_hub_spoke = {'name': self.ol_name,
                             'topology': {"topologyType": 2, "useRegions": False},
                             'wanPorts': {"primary": ['1'], "backup": []},
                             'match': {'interfaceLabel': '4'}}
        self.ol_mesh = {'name': self.ol_name,
                        'topology': {"topologyType": 1, "useRegions": False},
                        'wanPorts': {"primary": ['1'], "backup": []},
                        'match': {'interfaceLabel': '4'}}

        self.init()
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sp_names]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        if self.tg_names: self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.vr_names=['VR1','VR4']
        self.vrs = createSpecificVRInfo(self.vr_names)

    def addRegions(self):
        self.step.genStep("Add regions %s." % self.regions)
        for region in self.regions:
            postGmsRestSession(GmsRestURL.REGIONS_NAME, {"regionName": region})

    def unassignRegions(self):
        sp_region = []
        self.step.genStep("Unassign regions to appliances.")
        for nepk in [self.ecva1_nepk, self.ecva2_nepk, self.ecva3_nepk,
                     self.ecvc1_nepk, self.ecvc2_nepk, self.ecvc3_nepk]:
            sp_region.append({"nePk": nepk, "regionId": 0})
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)

    def assignRegions(self):
        self.step.genStep("Assign Regions to appliances.")
        sp_region = []
        region_id = []
        regions_rest = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for region in self.regions:
            for data in regions_rest:
                if region == data['regionName']:
                    region_id.append(data['regionId'])
        for nepk in [self.ecva1_nepk, self.ecva2_nepk, self.ecva3_nepk]:
            sp_region.append({"nePk": nepk, "regionId": region_id[0]})
        for nepk in [self.ecvc1_nepk, self.ecvc2_nepk, self.ecvc3_nepk]:
            sp_region.append({"nePk": nepk, "regionId": region_id[1]})
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)

    def removeRegions(self):
        self.step.genStep("Remove regions: %s." % self.regions)
        rest_data = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for region in self.regions:
            for data in rest_data:
                if region == data['regionName']:
                    self.step.genStep("Remove region: %s." % region)
                    deleteGmsRestSession(GmsRestURL.REGION_DELETE % data['regionId'])
        time.sleep(90)

    def applyOverlay(self):
        if self.ol == None:
            self.ol = {'name': self.ol_name,
                       'topology': {"topologyType": 2, "useRegions": True},
                       'wanPorts': {"primary": ['1'], "backup": []},
                       'match': {'interfaceLabel': '4'}}
        self.step.genStep("Add overlay %s and apply it to the appliance." % self.ol)
        self.ol_id = self.gms_rest.addOverlay(self.ol)
        self.gms_rest.addApplyOverlays(overlayid=self.ol_id,
                                       nepk=[self.ecva1_nepk, self.ecva2_nepk, self.ecva3_nepk,
                                             self.ecvc1_nepk, self.ecvc2_nepk, self.ecvc3_nepk])
        time.sleep(90)

    def getApplianceIDs(self):
        sps = [ApMgmGlobals.getApplianceByIndex(x) for x in ['a1', 'a2', 'a3', 'a4', 'b1', 'b2', 'b3', 'c1', 'c2', 'c3']]
        if SystemVxoaMultiRegionsTemp.ECVA1_NEPK == None:
            ids = []
            names = []
            appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
            mgmt_ips = [sps[x]['mgmt_addr'] for x in range(len(appliances))]
            for mgmt_ip in mgmt_ips:
                for app in appliances:
                    if mgmt_ip == app['IP']:
                        ids.append(app['id'])
                        names.append(app['hostName'])
                        self.step.genInfo("Appliance %s NEPK: %s." % (app['hostName'], app['id']))
                        break
            SystemVxoaMultiRegionsTemp.ECVA1_NEPK, SystemVxoaMultiRegionsTemp.ECVA2_NEPK, \
            SystemVxoaMultiRegionsTemp.ECVA3_NEPK, SystemVxoaMultiRegionsTemp.ECVA4_NEPK, \
            SystemVxoaMultiRegionsTemp.ECVB1_NEPK, SystemVxoaMultiRegionsTemp.ECVB2_NEPK, \
            SystemVxoaMultiRegionsTemp.ECVB3_NEPK, SystemVxoaMultiRegionsTemp.ECVC1_NEPK, \
            SystemVxoaMultiRegionsTemp.ECVC2_NEPK, SystemVxoaMultiRegionsTemp.ECVC3_NEPK = ids
            SystemVxoaMultiRegionsTemp.ECVA1_NAME, SystemVxoaMultiRegionsTemp.ECVA2_NAME, \
            SystemVxoaMultiRegionsTemp.ECVA3_NAME, SystemVxoaMultiRegionsTemp.ECVA4_NAME, \
            SystemVxoaMultiRegionsTemp.ECVB1_NAME, SystemVxoaMultiRegionsTemp.ECVB2_NAME, \
            SystemVxoaMultiRegionsTemp.ECVB3_NAME, SystemVxoaMultiRegionsTemp.ECVC1_NAME, \
            SystemVxoaMultiRegionsTemp.ECVC2_NAME, SystemVxoaMultiRegionsTemp.ECVC3_NAME = names


    def formatRoutes(self, ips):
        routes = []
        list(map(lambda x: routes.append(re.findall(r'.*\.', x)[0] + '0/24'), ips))
        self.step.genInfo("Routes: %s." % routes)
        return routes

    def verifyRoutes(self, nepk, exp_routes, attributes, num=1):
        self.step.genStep("Verify routes %s with attributes %s num %s exist." % (exp_routes, attributes, num))
        # segment id for Default segment is '0'
        #segment = '0'
        for iter in range(30):
            logging.info("Iteration #%s:" % (iter + 1))
            flag = 1
            #routes = getGmsRestSession(GmsRestURL.SUBNETS_FALSE_NEPK % nepk)['subnets'][segment]['entries']
            routes = getGmsRestSession(GmsRestURL.SUBNETS_FALSE_NEPK % nepk)['subnets']['entries']
            act_routes_attributes = [[] for x in range(num)]
            for i, route in enumerate(exp_routes):
                logging.info("Expected route %s: %s" % (i, route))
                routes_act = [x for x in routes if route == x['state']['prefix']]
                self.step.genInfo("Act routes: %s." % routes_act)
                if len(routes_act) < num:
                    flag = 0
                    break
                assert_true(len(routes_act) == num)

                # Trim routes
                for n in range(num):
                    route_dict = {}
                    for key in list(attributes[n][i].keys()):
                        route_dict[key] = routes_act[n]['state'][key]
                    act_routes_attributes[n].append(route_dict)
            if flag == 0:
                time.sleep(5)
                continue
            break

        if flag == 0:
            assert_true(False, "Route verification failed: less than expected number of routes")
        if num:
            act = []
            exp = []
            list(map(lambda x: act.extend(x), act_routes_attributes))
            list(map(lambda x: exp.extend(x), attributes))
            # act.sort()
            # exp.sort()
            act = sorted(act, key=sort_key_func)
            exp = sorted(exp, key=sort_key_func)
            self.step.genInfo("Act attr: %s, exp attr: %s." % (act, exp))
            logging.info("act == exp: %s" % (act == exp))
            assert_equal(act, exp)

    def enableRegionalRouting(self, enable=True):
        self.step.genStep("%s Regional Routing on GMS." % ('Enable' if enable else 'Disable'))
        overlay_manager_settings = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        overlay_manager_settings['enableInterRegionRouting'] = enable
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_manager_settings)
        time.sleep(120)

    def enableSunetSharing(self):
        self.step.genStep("Enable subnet sharing on each appliance.")
        for spsession in self.spsessions:
            spsession.execute("system auto-subnet add-local-asn")
            spsession.execute("system auto-subnet add-local-lan enable")

    def allowBGPRedistribute(self):
        self.step.genStep("Allow BGP Routes redistribution on each appliance.")
        for spsession in self.spsessions:
            spsession.execute("rtmap default_rtmap_to_subsh 65525 set setstr action:permit")
            spsession.execute("rtmap default_rtmap_to_subsh 65535 set setstr action:permit")

    def addStaticRoutes(self):
        for i, route in enumerate(self.static_routes):
            self.step.genStep("Add static route %s on appliance %s." % (route, self.sps[i]['name']))
            #self.spsessions[i].execute("subnet %s segment Default nexthop 0.0.0.0 interface wan0" % route)
            self.spsessions[i].execute("subnet %s nexthop %s interface wan0" % (route, self.nexthop_ips[i]))

    def delStaticRoutes(self):
        for i, spsession in enumerate(self.spsessions):
            self.step.genStep("Delete static routes on appliance %s." % self.sps[i]['name'])
            subnets = spsession.execute("show subnet dump")
            cfg_subnets = re.findall('([0-9./]+|default) via ([0-9.]+).*CFG', subnets) + re.findall(
                r'^([0-9./]+|default) dev.*CFG', subnets, re.M)
            for sub in cfg_subnets:
                if len(sub) == 2:
                    spsession.execute(
                        "no subnet %s nexthop %s" % ('0.0.0.0/0' if sub[0] == 'default' else sub[0], sub[1]))
                else:
                    spsession.execute("no subnet %s" % ('0.0.0.0/0' if sub == 'default' else sub))

    def configureHubs(self):
        hubs = [self.ecva1_nepk, self.ecva2_nepk, self.ecvc1_nepk]
        all_app = hubs + [self.ecva3_nepk, self.ecvc2_nepk, self.ecvc3_nepk]
        for nepk in all_app:
            if nepk in hubs:
                self.step.genStep("Configure appliance %s as hub." % nepk)
                postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % nepk,
                                   {'id': nepk, 'networkRole': 1})
            else:
                self.step.genStep("Configure appliance %s as spoke." % nepk)
                postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % nepk,
                                   {'id': nepk, 'networkRole': 0})
        time.sleep(60)

    def configureEBGP(self):
        bgp_name = ['a3', 'c3']
        self.step.genStep("Configure EBGP on VR")
        self.ConfigVR(self.bgp_vr_a3,VR=self.vrs[0])
        self.ConfigVR(self.bgp_vr_c3,VR=self.vrs[1])
        for i, name in enumerate(bgp_name):
            self.step.genStep("Configure EBGP on appliance %s." % name)
            try:
                self.step.genInfo("Remove neighbors.")
                appliancePostBySp(RestURL.BGP_CONFIG_NEIGHBOR, {}, self.sps[self.sp_names.index(name)])
            except:
                self.step.genInfo("Remove done.")
            cmds = ['bgp disable',
                    'bgp router-id %s' % self.bgp_router[i],
                    'bgp as-path-advertise enable',
                    'bgp asn %s' % self.bgp_asn[i],
                    'bgp neighbor %s export-map 4294967295' % self.bgp_peer[i],
                    'bgp neighbor %s local-interface lan1' % self.bgp_peer[i],
                    'no bgp neighbor %s next-hop-self enable' % self.bgp_peer[i],
                    'bgp neighbor %s remote-as %s' % (self.bgp_peer[i], self.bgp_remote_asn[i]),
                    'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.bgp_peer[i],
                    'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.bgp_peer[i],
                    'bgp enable']
            list(map(lambda x: self.spsessions[self.sp_names.index(name)].execute(x), cmds))
        for i, name in enumerate(bgp_name):
            self.step.genStep("Verify BGP on appliance %s is established." % name)
            for j in range(10):
                state = applianceGetBySp(RestURL.BGP_STATE, self.sps[self.sp_names.index(name)])
                try:
                    act_state = str(state['neighbor']['neighborState'][0]['peer_state'])
                except:
                    act_state = 0
                if act_state == '6':
                    self.step.genInfo("Established.")
                    break
                self.step.genInfo("Sleep 30 seconds.")
                time.sleep(30)
            assert_false(j == 9)

    def restoreHubs(self):
        all_nepk = [self.ecva1_nepk, self.ecva2_nepk, self.ecva3_nepk, self.ecvc1_nepk, self.ecvc2_nepk, self.ecvc3_nepk]
        for nepk in all_nepk:
            self.step.genStep("Configure appliance %s as spoke." % nepk)
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % nepk,
                               {'id': nepk, 'networkRole': 0})

    def removeEBGP(self):
        bgp_name = ['a3', 'c3']
        for i, name in enumerate(bgp_name):
            self.step.genStep("Remove EBGP on appliance %s." % name)
            try:
                self.step.genInfo("Remove neighbors.")
                appliancePostBySp(RestURL.BGP_CONFIG_NEIGHBOR, {}, self.sps[self.sp_names.index(name)])
            except:
                self.step.genInfo("Remove done.")

    def addLabels(self):
        self.step.genStep("Add labels to interfaces.")
        for i, sp in enumerate(self.sps):
            cmds = [x for x in sp['init_script'].splitlines() if 'system rout' in x]
            list(map(lambda x: self.spsessions[i].execute(x), cmds))
            self.spsessions[i].execute("write memory")

    def removeOverlayMrss(self):
        overlays_dict = self.gms_rest.getOverlays()
        for overlay in overlays_dict:
            if overlay['name'] == self.ol_name:
                self.step.genStep("Remove overlay %s." % self.ol_name)
                self.gms_rest.delOverlays(overlay['id'])
        time.sleep(10)

    def verifyTunnelsUp(self):
        for i, count in enumerate(self.tunnels_up_count):
            double_count = count * 2
            self.step.genStep("Verify %s tunnels are up on appliance %s." % (double_count, self.sps[i]['name']))
            self.tun_cli.verifyTunnelsUpCount(self.spsessions[i], double_count, loops=30)

    def verifyRoutingPeers(self):
        sp_names = ['a1', 'a2', 'a3', 'c1', 'c2', 'c3']
        act_routing_peers = []
        self.step.genStep("Get Routing Peers using REST API.")
        for name in sp_names:
            peers = []
            peers_rest = applianceGetByIndex(RestURL.SUBNETS_STATE_PEERSINFO, name)
            for pr in peers_rest:
                peers.append(pr['peerName'])
            act_routing_peers.append(peers)

        for i, peers in enumerate(act_routing_peers):
            self.step.genStep("Verify routing peers on appliance %s." % sp_names[i])
            act_routing_peers[i].sort()
            self.exp_routing_peers[i].sort()
            self.step.genInfo("Routing Peers: act: %s, exp: %s." % (act_routing_peers[i], self.exp_routing_peers[i]))
            assert_equal(act_routing_peers[i], self.exp_routing_peers[i])

    def ConfigVR(self,cmd,VR=None):
        if VR==None:
            VR=self.vrs[0]
        self.step.genStep('CLI cmd to be configured:{}'.format(cmd))
        VR['vr_sess'].execute('config terminal')
        for c in cmd:
            o=VR['vr_sess'].execute(c)
            logging.info('{}'.format(o))

    def restore(self):
        pass

    def systemVxoaMultiRegionsTemp(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.restore()
            if self.tg_names: clearAllTgInfos(self.tgs)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
