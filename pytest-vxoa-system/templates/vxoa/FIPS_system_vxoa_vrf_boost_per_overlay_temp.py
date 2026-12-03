import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_boost_common_temp import SystemVxoaVrfBoostCommonTemp

class FipsSystemVxoaVrfBoostPerOverlayTemp(SystemVxoaVrfBoostCommonTemp, FlowsHelpers):
    """
    Steps of this template:
    1. Create overlay on gms
    2. Apply overlay to appliance
    3. Send traffic and verify traffic
    author: ytan
    """
    #Overload the 'init' method to initialize appliance variable
    def init_sps(self):
        self.spa = None
        self.spb = None

    #Overload the 'init' method to initialize variable
    def init(self):
        pass

    #Overlay the 'before' method to do some pre-setup
    def before(self):
        pass
    
    #Overload the 'after' method to exeucte steps after testing
    def after(self):
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.vrf_init()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.init_sps()
        # Nodes info for both appliances
        self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)), dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        # CLI Sessions for both appliances
        self.sspsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = [None, None]
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.flow_test = {}
        self.ol_id = None
        self.ol = None
        self.isBoost = True
        # self.ips = [self.tb_para['tga1-eth1'], self.tb_para['tga2-eth1'], self.tb_para['tgb1-eth1'], self.tb_para['tgb2-eth1']]
        self.ips = [self.tb_para['tga-eth1'], self.tb_para['tgb-eth1']]
        self.port = self.drive_data['port']
        self.restoreLabels()
        #configLocalSubnetsSharing(self.sspsessions[0], status="enable", side='both')
        #configLocalSubnetsSharing(self.sspsessions[1], status="enable", side='both')
        self.beyond8210 = compareApplianceVersion(self.sspsessions[0], (lab_credentials.get('ip_0368')))
        self.beyond8300 = compareApplianceVersion(self.sspsessions[0], (lab_credentials.get('ip_0369')))
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.interfaces = ['lan1', 'lan0']
        self.vrfs = ["Default", self.drive_data['all_segments'][0]]
        self.zones = ["Default", "Default"]
        self.redistmaps = self.drive_data['redistmaps']
        self.rtmap_default = self.redistmaps[0]
        self.rtmap_red = self.redistmaps[1]
        self.init()

    def add_Apply_Overlay(self):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.sspsessions)
        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.sspsessions))
        self.ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with Boost License set to %s and apply it to appliances." % (self.ol, self.isBoost))
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()

        self.step.genStep("Add acl on both appliances.")
        self.acl_name = genRandomChar("alphabet", 8)
        for spsession in self.sspsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        data = {"name": self.ol, "match": {"acl": self.acl_name},
                'boostTraffic': self.isBoost,
                "overlayFallbackOption": 2,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [wan_labels[self.drive_data['wan_labels'][1]]]}}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.tCli.verifyTunnelsUpCount(self.sspsessions[0], max_tun=3, loops=40, interval=20)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

    def systemVxoaVrfBoostPerOverlayTemp(self):
        self.add_Apply_Overlay()

        self.before()

        if len(self.flow_test) > 0:
            pingAbort(self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])

            for flow_type,flow_value in  self.flow_test.items():
                self.send_Verify_Traffic(self.tgs[1], self.tgs[0] , self.port, protocol=flow_type, opt=flow_value["opt"], route=flow_value["route"])
        
        self.after()

    def verifyFlowsCount(self, spsession, expected, loops=30, interval=10, ports=[]):
        # Verify Flows count is consistent with "expected"(expected number) in specified loops.
        # In every loop, print the current flows
        # Below variables should be defined in test case
        # self.other_app: 'no' - current appliance, 'yes' - another appliance
        # return self.flows: get flows that satisfy with the expected count
        for i in range(loops):
            self.flows = self.fCli.getFlows(spsession, ports)

            if expected == 0 and self.flows['Result'] == False:
                return True
            logging.info("---------Loop %s: %s." % (i + 1, self.flows["Flows"]))
            if len(self.flows["Flows"]) >= 1:
                return True
            time.sleep(interval)
        return False

    def send_Verify_Traffic(self, server_tg, client_tg, port, protocol='udp', opt={}, route={}):
        self.sspsessions[0].execute("active-flows reset-all")
        self.step.genStep("Start %s traffic testing." % protocol)
        if protocol == "udp" or protocol == "tcp":
            sendTrafficsOnPortsByIperf(server_tg, client_tg, port, protocol=protocol)
        elif protocol == "ping":
            pinging(client_tg, server_tg)

        time.sleep(10)
        ports = port if protocol == 'tcp' or protocol == 'udp' else ['0']
        assert_true(self.verifyFlowsCount(self.sspsessions[0], 1, ports=ports))

        if len(opt) > 0:
            self.step.genStep("Get flow details - Optimization section.")

            details = None
            is_ok = True
            for i in range(10):
                is_ok = True
                flow_details = self.getFlowDetailRestByIPOthers(col=17, val=ports[0], ips=self.ips, other_app="no")
                if "Optimization" in list(flow_details['General'].keys()):
                    details = flow_details['General']['Optimization']
                if "Optimization" in list(flow_details.keys()):
                    details = flow_details['Optimization']['Optimization']
                self.step.genStep("Verify option values are correct.")
                for opt_key, opt_value in opt.items():
                    self.step.genInfo(
                        "Key: %s, Expect value: %s, Actual value: %s" % (opt_key, opt_value, details[opt_key]))
                    if details[opt_key] == opt_value:
                        continue
                    else:
                        is_ok = False
                        break
                if is_ok:
                    break
                else:
                    time.sleep(10)
            for opt_key, opt_value in opt.items():
                self.step.genInfo("Key:%s, Expected value:%s, Actual value:%s" %
                                  (opt_key, opt_value, details[opt_key]))
                assert_true(details[opt_key] == opt_value)

        if len(route) > 0:
            self.step.genStep("Get flow details - Route section.")
            details = self.getFlowDetailRestByIPOthers(col=17, val=ports[0], ips=self.ips, other_app="no")['General']['Route']

            self.step.genStep("Verify route option values are correct.")
            for route_key, route_value in route.items():
                if "Priority in Map" == route_key:
                    if "Priority in Map" in list(details.keys()):
                        self.step.genInfo("Key:%s, Expected route value:%s, Actual route value:%s" %
                                          (route_key, route_value, details[route_key]))
                        assert_true(route_value in details[route_key])
                    if "Priority in Map (ACL)" in list(details.keys()):
                        self.step.genInfo("Key:%s, Expected route value:%s, Actual route value:%s" %
                                          (route_key, route_value, details["Priority in Map (ACL)"]))
                        assert_true(route_value in details["Priority in Map (ACL)"])
                else:
                    self.step.genInfo("Key:%s, Expected route value:%s, Actual route value:%s" %
                                      (route_key, route_value, details[route_key]))
                    assert_true(route_value in details[route_key])

        self.step.genStep("Stop traffic.")

        if protocol == "udp" or protocol == "tcp":
            abortSendTrafficsByIperf(server_tg, client_tg)
        elif protocol == "ping":
            pingAbort(client_tg)

        self.sspsessions[0].execute("active-flows reset-all")

    def restoreLabels(self):
        for num, sess in enumerate(self.sspsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def getTunnelByOverlay(self, spsession, overlay):
        ret = spsession.execute("show tunnel %s" % overlay)
        name = re.findall("%s\((.*\))" % overlay, ret)[0].split(")")[0]
        return name

    def create_auto_opt_route_policies(self, spa):
        '''
        Adds a rule to map1,
        select protocol ICMP, TCP,UDP
        :return:
        '''
        self.step.genStep("post data to add new map1 to optimization policy")
        data_to_post ={"options":{"activeMap":"map1"},"data":{"map1":{"prio":
                       {"10020":{"comment":"","set":{"0":{"payload_ena":True,"proxy_type":"ssl","netmem_mode":1,"header_ena":True,"adv_options":{"wan_congestion_control":2,"wan_window_scale_factor":8,"slow_lan_threshold":9,"w2l_buf_max":4000000,"l2w_buf_max":4000000,"tcp_coalesce":1,"tcp_lan_opt":1,"tcp_rpol_override":1,"tcp_auto_reset":0,"tcp_mss_cap":1,"tcp_ibl":0,"tcp_e2efin":1,"tcp_slowlan_winpenalty": 1,"tcp_persistdrop":120,"tcp_lanside_wsfclamp":0,"tcp_keepidle":600,"tcp_keepcnt":8,"tcp_keepintvl":30}}},"match":{"0":{"acl":"","protocol":"tcp","either_port": "443"}}},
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

    def configureBoostLicenseUnderDeployment(self, boost=None, boost_flag=True, boost_plus_flag=True):
        self.step.genStep("Under deployment page configure boost on appliances")
        for sp in self.sps:
            deployment_rest = applianceGetBySp(RestURL.DEPLOYMENT, sp)
            deployment_rest['sysConfig']['license']['ecBoostBW'] = boost
            deployment_rest['sysConfig']['license']['ecBoost'] = boost_flag
            deployment_rest['sysConfig']['license']['ecPlus'] = boost_plus_flag
            appliancePostBySp(RestURL.DEPLOYMENT, deployment_rest, sp)


    # Overload the 'tearDown_Case' method restore specified configuration related case
    def tearDown_Case(self):
        pass

    def tearDown(self):
        try:
            self.tearDown_Case()
            if len(self.tgs) > 0:
                abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
                pingAbort(self.tgs[0])
                clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            for spsession in self.sspsessions:
                spsession.execute('no access-list %s 10' % self.acl_name)
            list(map(lambda x: x.close(), self.sspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
