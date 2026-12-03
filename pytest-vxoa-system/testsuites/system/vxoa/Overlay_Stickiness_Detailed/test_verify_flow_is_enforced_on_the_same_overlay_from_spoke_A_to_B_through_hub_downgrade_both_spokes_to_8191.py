import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_test,
    pytest.mark.Overlay_Stickiness_Detailed,
    pytest.mark.skip()
]
class TestVerifyFlowIsEnforcedOnTheSameOverlayFromSpokeAToBThroughHubDowngradeBothSpokesTo8191(SystemVxoaVerifyFlowIsEnforcedTemp,TestCase):
    """
    testcase-27
    Downgrade both spokes to 8.1.9.1.  Verify that the flow is getting enforced  on the same overlay from the source spoke appliance A to spoke appliance B through hub appliance
    author:wwei

    """


    def test_TestVerifyFlowIsEnforcedOnTheSameOverlayFromSpokeAToBThroughHubDowngradeBothSpokesTo8191(self):

        self.orig_version = ApMgmGlobals.getApVer()
        self.beyondTestVersion = compareApplianceVersion(self.spsessions[0], self.test_version)
        self.step.genStep("Fresh install appliances to %s using upgrade script." % self.test_version)
        UpgradeAppliance.main(['', '-t', self.tb, '-b', self.test_version])



        self.step.genStep("Verify appliance is installed correctly.")
        assert_true(self.test_version in self.getCurrentVersion())

        self.setUp()


        self.step.genStep("configure a route on offshore6vxa")
        routes_configured_data={"prefix":{"0.0.0.0/0":{"advert":True,"advert_bgp":False,"advert_ospf":False,"nhop":{"0.0.0.0":{"interface":{"default":{"dir":"ANY","metric":"30"}}}}}}}
        appliancePost("subnets3/configured",routes_configured_data)

        self.configureRoutes()

        gmsrest = GmsRest()
        gmsrest.pushLabels()
        self.step.genStep("configure labels on deployment.")
        self.configLablesOnDeployment()
        self.configureLocallanLocalwan()


        self.step.genStep("Make sure enforce overlay is disabled on Hub.")
        self.spsessions[0].execute("system enforce-overlay disable")

        self.step.genStep("Have Overlay1 and Overlay2 created with Overlay1 has more priority")
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))

        self.step.genStep("configure offshore6-ecva as hub")
        postGmsRestSession(tail_url="appliance/networkRoleAndSite?nePk="+self.nepk['offshore6-ecva'], post_data={"id": self.nepk['offshore6-ecva'], "networkRole": 1})

        self.configureTwoOverlay()

        self.step.genStep("apply overlay Overlay_2 on vxa,vxb,vxd")
        #apply_overlay_data_2={"1":[self.nepk['offshore6-ecva'],self.nepk['offshore6-ecvb'],self.nepk['offshore6-ecvd']],"2":[self.nepk['offshore6-ecva'],self.nepk['offshore6-ecvb'],self.nepk['offshore6-ecvd']]}
        apply_overlay_data_2 = [
            {"nePk": self.nepk['offshore6-ecva'], "overlayId": "1"},
            {"nePk": self.nepk['offshore6-ecvb'], "overlayId": "1"},
            {"nePk": self.nepk['offshore6-ecvd'], "overlayId": "1"},
            {"nePk": self.nepk['offshore6-ecva'], "overlayId": "2"},
            {"nePk": self.nepk['offshore6-ecvb'], "overlayId": "2"},
            {"nePk": self.nepk['offshore6-ecvd'], "overlayId": "2"}
        ]
        postGmsRestSession(tail_url="gms/overlays/association", post_data=apply_overlay_data_2)

        self.step.genStep(" Create a route policy on hub with priority of 110 with matching criteario of source of spoke1 lan subnet and destinaiton of spoke2 lan subnet, with the set action of destnation of Overlay2's overlay tunnel")

        offshore6vxb_subnet=self.drive_data["offshore6-ecvb_subnet"][0]
        offshore6vxd_subnet=self.drive_data["offshore6-ecvd_subnet"][0]
        time.sleep(120)


        info = self.spsessions[0].execute("show tunnel brief")
        offshore6_vxb_Overlay2 = re.findall(r'Tunnel to_offshore6-ecvb_Overlay2\((.*)\) state', info)[0]
        offshore6_vxd_Overlay2 = re.findall(r'Tunnel to_offshore6-ecvd_Overlay2\((.*)\) state', info)[0]

        data_110={"comment":"","set":{"0":{"down_action":"pass-through","auto_overlay":0,"drop_ena":False,"auto_ena":False,"passthru_ena":False,"passthru_shape_ena":True,"tun_pri":offshore6_vxd_Overlay2,"peer":"","auto_prefif":"none","auto_mod":"default"}},"match":{"0":{"src_ip":offshore6vxb_subnet,"dst_ip":offshore6vxd_subnet}}}
        data_120={"comment":"","set":{"0":{"down_action":"pass-through","auto_overlay":0,"drop_ena":False,"auto_ena":False,"passthru_ena":False,"passthru_shape_ena":True,"tun_pri":offshore6_vxb_Overlay2,"peer":"","auto_prefif":"none","auto_mod":"default"}},"match":{"0":{"src_ip":offshore6vxd_subnet,"dst_ip":offshore6vxb_subnet}}}
        data={"data":{"map1":{"prio":{"110":data_110,"120":data_120}}}}
        appliancePost("routeMaps",data)

        self.step.genStep("start traffic from tgb1 to tgd1.")
        sendTrafficsOnPortsByTcpPerf(self.tgd1,self.tgb1,ports=['2481'])
        time.sleep(5)

        self.step.genStep("get flows")
        flows = applianceGet("flows?filter=all&uptime=anytime&bytes=total")

        rx_action_1=''
        lan_routing_1=''
        priority_in_map_1=0

        self.step.genStep("get flow details for id and seq")
        flowsdetails_1=self.getAppointedflowDetail(flows,port=2481,id_i=0,seq_i=0)

        rx_action_1=self.getParaValueInGeneralRoute(flowsdetails_1,para_key='Rx Action')
        lan_routing_1=self.getParaValueInGeneralRoute(flowsdetails_1,para_key='LAN routing')
        priority_in_map_1=self.getPriorityInMap(flowsdetails_1,para_key='Priority in Map')

        self.step.genStep("rx_action_1:%s"%(rx_action_1))
        assert_true('to_offshore6-ecvb_Overlay1' in rx_action_1)

        self.step.genStep("lan_routing_1:%s"%(lan_routing_1))
        assert_true('HAIRPIN1' in lan_routing_1)

        self.step.genStep("priority_in_map_1:%s"%(priority_in_map_1))
        assert_true(priority_in_map_1==120)

        tx_action_2 = ''
        lan_routing_2 = ''
        priority_in_map_2=0

        self.step.genStep("get flow details for id and seq")
        flowsdetails_2=self.getAppointedflowDetail(flows,port=2481,id_i=1,seq_i=1)

        tx_action_2 = self.getParaValueInGeneralRoute(flowsdetails_2, para_key='Tx Action')
        lan_routing_2 = self.getParaValueInGeneralRoute(flowsdetails_2, para_key='LAN routing')
        priority_in_map_2 = self.getPriorityInMap(flowsdetails_2, para_key='Priority in Map')

        self.step.genStep("tx_action_2:%s"%(tx_action_2))
        assert_true('to_offshore6-ecvd_Overlay2' in tx_action_2)

        self.step.genStep("lan_routing_2:%s"%(lan_routing_2))
        assert_true('HAIRPIN2' in lan_routing_2)

        self.step.genStep("priority_in_map_2:%s"%(priority_in_map_2))
        assert_true(priority_in_map_2==110)

        self.step.genStep("stop traffic.")
        abortSendTrafficsByTcpPerf(self.tgd1, self.tgb1)

        self.step.genStep("Make sure enforce overlay is enable on Hub.")
        self.spsessions[0].execute("system enforce-overlay enable")
        time.sleep(10)

        self.step.genStep("start traffic from tgb1 to tgd1 again.")
        sendTrafficsOnPortsByTcpPerf(self.tgd1, self.tgb1, ports=['2481'])
        time.sleep(5)

        self.step.genStep("get flows")
        flows_2= applianceGet("flows?filter=all&uptime=anytime&bytes=total")

        tx_action_3 = ''
        lan_routing_3 = ''
        priority_in_map_3=''

        self.step.genStep("get flow details for id and seq")
        flowsdetails_3 = self.getAppointedflowDetail(flows_2, port=2481, id_i=0, seq_i=0)

        tx_action_3 = self.getParaValueInGeneralRoute(flowsdetails_3, para_key='Tx Action')
        lan_routing_3 = self.getParaValueInGeneralRoute(flowsdetails_3, para_key='LAN routing')
        priority_in_map_3= self.getPriorityInMap(flowsdetails_3, para_key='Priority in Map')

        self.step.genStep("tx_action_3:%s"%(tx_action_3))
        assert_true('to_offshore6-ecvb_Overlay1' in tx_action_3)

        self.step.genStep("lan_routing_3:%s"%(lan_routing_3))
        assert_true('HAIRPIN1' in lan_routing_3)

        self.step.genStep("priority_in_map_3:%s"%(priority_in_map_3))
        assert_true('Enforce Overlay' in priority_in_map_3)

        tx_action_4 = ''
        lan_routing_4 = ''
        priority_in_map_4 = 0

        self.step.genStep("get flow details for id and seq")
        flowsdetails_4=self.getAppointedflowDetail(flows_2, port=2481, id_i=1, seq_i=1)

        tx_action_4 = self.getParaValueInGeneralRoute(flowsdetails_4, para_key='Tx Action')
        lan_routing_4 = self.getParaValueInGeneralRoute(flowsdetails_4, para_key='LAN routing')
        priority_in_map_4 = self.getPriorityInMap(flowsdetails_4, para_key='Priority in Map')

        self.step.genStep("tx_action_4:%s" % (tx_action_4))
        assert_true('to_offshore6-ecvd_Overlay1' in tx_action_4)

        self.step.genStep("lan_routing_4:%s" % (lan_routing_4))
        assert_true('HAIRPIN2' in lan_routing_4)

        self.step.genStep("priority_in_map_4:%s" % (priority_in_map_4))
        assert_true('Enforce Overlay' in priority_in_map_4)

        time.sleep(1)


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
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels_2'][0]]],
                             "backup": [wan_labels[self.drive_data['wan_labels_2'][1]]]},
                "internetPolicy": {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                   "localBreakout": {"primary": [wan_labels[self.drive_data['wan_labels_2'][1]]],
                                                     "backup": [wan_labels[self.drive_data['wan_labels_2'][0]]]}},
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
        return details


    def getCurrentVersion(self):
        if self.spsessions[0]: self.spsessions[0].close()
        self.spssession = ApplianceSession(ApMgmGlobals.getAppliance())
        response = self.spssession.execute("show version")
        version = re.findall(r'VXOA ([0-9\._]+)', response)[0]
        self.step.genInfo("Current version: %s." % version)
        return version



    def tearDown(self):
        try:
            self.step.genStep("Delete a route on offshore6vxa.")
            routes_configured_data = {"prefix": {}}
            appliancePost("subnets3/configured", routes_configured_data)

            self.step.genStep("Delete overlay.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()

            self.step.genStep("Delete all route policies.")
            list(map(lambda x: deleteRoutePolicies(x), self.spsessions))

            self.step.genStep("Delete offshore6vxa as hub")
            post_data = {"id": self.nepk['offshore6-ecva'], "networkRole": 0}
            postGmsRestSession("appliance/networkRoleAndSite?nePk="+self.nepk['offshore6-ecva'], post_data)

            abortSendTrafficsByTcpPerf(self.tgd1, self.tgb1)
            self.spsessions[0].execute("active-flows reset-all")
            time.sleep(10)

            self.step.genStep("Make sure that Overlay Stickiness is enabled on HUB.")
            self.spsessions[0].execute("system enforce-overlay enable")
            time.sleep(10)


            if self.orig_version not in self.spsessions[0].execute("show version concise"):
                self.step.genStep('Restore all appliances to the latest version.')
                UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])


        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass
















