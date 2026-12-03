import lab_credentials
from testsuites.system.common.system_helpers import FlowsHelpers
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import base64


class SystemVxoaVerifyFlowIsEnforcedTemp(FlowsHelpers, unittest.TestCase):
    """

    author: wwei
    """

    # Overload the 'init' method to initialize or change variable
    def init(self):
        pass

    # Overload the 'after' method for some special cases
    def after(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        '''drivedata path for temp'''
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        #self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        #self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        #self.spsessions = map(lambda x: ApplianceSession(x), self.sps)
        self.sps_name = ['ecva','ecvb','ecvc','ecvd']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        # self.gmsrest.renameInterfaceLabels()
        self.tgs = createSpecificTgInfos(tgs_name=['tgb1', 'tgd1','tga1'], params_match_rule='full')
        self.tgb1 = self.tgs[0]
        self.tgd1 = self.tgs[1]
        self.tga1=self.tgs[2]
        self.acl_name = "test_acl"
        self.img_srv = self.drive_data['img_srv'][1]
        self.acl_name = "test_acl"
        self.test_version=(lab_credentials.get('ip_0361') + "_77193")
        self.image_url = "http://" + self.img_srv + "/builds/releases/%s/image-%s.zip"
        self.tb = GmsTestGlobals.getTestbed().name
        self.appliances=getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks=[x['nePk'] for x in self.appliances]
        logger.info(self.nepks)
        logger.info(self.appliances)
        self.nepk = {}
        count = 0
        for i in self.appliances:
            self.nepk[i['hostName']] = self.nepks[count]
            count = count + 1

        logger.info(self.nepk)


    def SystemVxoaVerifyFlowIsEnforcedTemp(self):
        pass


    def getAppointedflowDetail(self,flows,port,id_i,seq_i):
        data = flows['flows']
        new_data = []
        for data_son in data:
            for data_son_son in data_son:
                if data_son_son == port:
                    new_data.append(data_son)

        id = new_data[id_i][0]
        seq = new_data[seq_i][1]
        flowsdetails_1 = applianceGet("flowDetails2/?id=%s&seq=%s" % (id, seq))
        return flowsdetails_1

    def getFlowDetailsForIdAndSeq(self,flows,id,seq):
        id = flows[0]
        seq = flows[1]
        flows_details_ex_2 = applianceGet("flowDetails2/?id=%s&seq=%s" % (id, seq))


    def getPriorityInMap(self, flowsdetails,para_key):
        para_value=0
        Simplify_data_1 = flowsdetails[0]
        for data_son in Simplify_data_1['General']['Route']:
            if para_key in data_son:
                para_value = data_son[para_key]
                return para_value

    def getParaValueInGeneralRoute(self,flowsdetails,para_key):
        para_value = ""
        Simplify_data_1 = flowsdetails[0]
        for data_son in Simplify_data_1['General']['Route']:
            if para_key in data_son:
                para_value = data_son[para_key]
                return para_value


    def add_Apply_Overlay(self,overlay_name,match_value):
        self.ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' and apply it to appliances." % self.ol)
        lan_labels = self.gmsrest.getLANLabels()
        wan_labels = self.gmsrest.getWANLabels()
        data = {"name": overlay_name,
                'boostTraffic': False,
                "overlayFallbackOption": 2,
                "bondingPolicy": 2,
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [wan_labels[self.drive_data['wan_labels'][1]]]},
                "internetPolicy": {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                   "localBreakout": {"primary": [wan_labels[self.drive_data['wan_labels'][1]]],
                                                     "backup": [wan_labels[self.drive_data['wan_labels'][0]]]}},
                "match":match_value,
                "topology": {"topologyType": 2, "hubs": [self.nepk['offshore6-ecva']], "useRegions": False}
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        #self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=5, loops=40, interval=20, passthroughinclude=True)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)


    def getFlowDetailRest(self, src_ip, dst_ip, port, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)


    def verifySaasUserdefinedAppInFlowsParameters(self,flows_data,arg1,arg2):
        '''
        check Ecorg and sqasaas in flows(parameters)
        '''
        counter = 0
        target_data = []
        for col_data in flows_data["flows"]:
            marker_1 = 0
            marker_2 = 0
            for list_col_data in col_data:
                if arg1 in str(list_col_data):
                    marker_1 = 1
                if arg2 in str(list_col_data):
                    marker_2 = 1
                if marker_1 == 1 and marker_2 == 1:
                    target_data = flows_data["flows"][counter]
                    break
            counter = counter + 1
        assert_true(target_data)
        self.step.genStep("then the flows %s" % (target_data))
        return target_data


    def configLablesOnDeployment(self):
        self.spsessions[0].execute(("system router rtr3 ip " + lab_credentials.get('ip_1188') + " label 1"))
        self.spsessions[0].execute(("system router rtr4 ip " + lab_credentials.get('ip_1194') + " label 2"))

        self.spsessions[1].execute(("system router rtr3 ip " + lab_credentials.get('ip_1203') + " label 1"))
        self.spsessions[1].execute(("system router rtr4 ip " + lab_credentials.get('ip_1209') + " label 2"))

        self.spsessions[2].execute(("system router rtr3 ip " + lab_credentials.get('ip_1189') + " label 1"))
        self.spsessions[2].execute(("system router rtr4 ip " + lab_credentials.get('ip_1195') + " label 2"))

        self.spsessions[3].execute(("system router rtr3 ip " + lab_credentials.get('ip_1204') + " label 1"))
        self.spsessions[3].execute(("system router rtr4 ip " + lab_credentials.get('ip_1210') + " label 2"))


    def configureLocallanLocalwan(self):
        self.spsessions[0].execute("system auto-subnet add-local-lan enable")
        self.spsessions[0].execute("system auto-subnet add-local-wan enable")

        self.spsessions[1].execute("system auto-subnet add-local-lan enable")
        self.spsessions[1].execute("system auto-subnet add-local-wan enable")

        self.spsessions[2].execute("system auto-subnet add-local-lan enable")
        self.spsessions[2].execute("system auto-subnet add-local-wan enable")

        self.spsessions[3].execute("system auto-subnet add-local-lan enable")
        self.spsessions[3].execute("system auto-subnet add-local-wan enable")


    def configureRoutes(self):
        if compareApplianceVersion(self.spsessions[0],(lab_credentials.get('ip_0369'))):
            vxa_routes={"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True,"add_local_metric":50,"add_local_asn":False,"add_local_communities":False,"local_communities":"","rtmap_to_subshare":"default_rtmap_to_subsh"}}
            appliancePostBySp('system',vxa_routes,self.sps[0])

            vxb_routes={"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True,"add_local_metric":50,"add_local_asn":False,"add_local_communities":False,"local_communities":"","rtmap_to_subshare":"default_rtmap_to_subsh"}}
            appliancePostBySp('system',vxb_routes,self.sps[1])

            vxd_routes={"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True,"add_local_metric":50,"add_local_asn":False,"add_local_communities":False,"local_communities":"","rtmap_to_subshare":"default_rtmap_to_subsh"}}
            appliancePostBySp('system',vxd_routes,self.sps[3])
        else:
            data={"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True,"add_local_metric":50,"redist_bgp":False,"redist_ospf":False,"redist_ospf_metric":0,"redist_ospf_filter":0,"add_local_asn":False,"add_local_communities":False,"local_communities":""}}
            appliancePostBySp('system',data,self.sps[0])
            appliancePostBySp('system',data,self.sps[1])
            appliancePostBySp('system',data,self.sps[3])


    def configureTwoOverlay(self):
        self.step.genStep("configure overlay named Overlay1")
        Overlay_1_data ={"name":"Overlay1","topology":{"topologyType":1},"match":{"acl":""},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":[],"backup":[],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","boostTraffic":False,"overlayFallbackOption":3,"internetPolicy":{"policyList":["backhaul_via_overlay"]},"lanDscp":"trust-lan","wanDscp":"be","zoneId":0}
        postGmsRestSession(tail_url="gms/overlays/config", post_data=Overlay_1_data)

        Overlay_1_data2 ={"1":{"0":{"name":"Overlay1","id":1,"topology":{"topologyType":2,"hubs":[],"useRegions":False,"externalHubs":[]},"match":{"overlayAcl":"{\"data\":{\"Overlay_Overlay1\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":["1"],"backup":["2"],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","tunnelUsagePolicy":{},"boostTraffic":False,"overlayFallbackOption":"3","lanDscp":"trust-lan","wanDscp":"be","internetPolicy":{"policyList":["backhaul_via_overlay"],"localBreakout":{"primary":[],"backup":[]}},"zoneId":0}}}
        putGmsRestSession(tail_url="gms/overlays/config/regions", put_data=Overlay_1_data2)

        self.step.genStep("configure overlay named Overlay2")
        Overlay_2_data ={"name":"Overlay2","topology":{"topologyType":1},"match":{"acl":""},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":[],"backup":[],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","boostTraffic":False,"overlayFallbackOption":3,"internetPolicy":{"policyList":["backhaul_via_overlay"]},"lanDscp":"trust-lan","wanDscp":"be","zoneId":0}
        postGmsRestSession(tail_url="gms/overlays/config", post_data=Overlay_2_data)

        Overlay_2_data2={"1":{"0":{"name":"Overlay1","id":1,"topology":{"topologyType":2,"hubs":[],"useRegions":False,"externalHubs":[]},"match":{"overlayAcl":"{\"data\":{\"Overlay_Overlay1\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":["1"],"backup":["2"],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","tunnelUsagePolicy":{"1":{"condition":1,"links":["1-1"]},"2":{"condition":2,"links":["1-1"]},"3":{"condition":1,"links":["2-2"]},"4":{"condition":2,"links":["2-2"]}},"boostTraffic":False,"overlayFallbackOption":"3","lanDscp":"trust-lan","wanDscp":"be","internetPolicy":{"policyList":["backhaul_via_overlay"],"localBreakout":{"primary":[],"backup":[]}},"zoneId":0}},"2":{"0":{"name":"Overlay2","id":2,"topology":{"topologyType":2,"hubs":[],"useRegions":False,"externalHubs":[]},"match":{"overlayAcl":"{\"data\":{\"Overlay_Overlay2\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":["1"],"backup":["2"],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","tunnelUsagePolicy":{},"boostTraffic":False,"overlayFallbackOption":"3","lanDscp":"trust-lan","wanDscp":"be","internetPolicy":{"policyList":["backhaul_via_overlay"],"localBreakout":{"primary":[],"backup":[]}},"zoneId":0}}}
        putGmsRestSession(tail_url="gms/overlays/config/regions", put_data=Overlay_2_data2)





    def tearDown(self):
        try:
            self.step.genStep("Close spa, spb and SNMP")
            abortSendTrafficsByTcpPerf(self.tgd1,self.tgb1)

            self.step.genStep("Delete a route on offshore6-ecva.")
            routes_configured_data={"prefix":{}}
            appliancePost("subnets3/configured", routes_configured_data)

            self.step.genStep("Delete Overlay.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()

            self.step.genStep("Delete route policies.")
            deleteRoutePolicies(self.spsessions[0])

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
