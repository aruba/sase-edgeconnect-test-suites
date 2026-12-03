from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import session
import re
import time
import copy
import lab_credentials

class SystemVxoaVRRPVrfExtendedTemp(object):
    """
    Steps of this template:
    Config VRRP


    author: wwei
    """

    # Overload the 'init' method to initialize variables
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        '''drivedata path for temp'''
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        #self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        #self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        #self.spsessions = map(lambda x: ApplianceSession(x), self.sps)
        self.sps_name=['autovls-ecva','autovls-ecvb', 'autovls-ecvc']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.gmsrest = GmsRest()

        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = [app['nePk'] for app in self.appliances]

        #self.gmsrest.renameInterfaceLabels()
        self.tgs = createSpecificTgInfos(tgs_name=['tga', 'tgb'], params_match_rule='full')
        self.tga = self.tgs[0]
        self.tgb = self.tgs[1]
        self.tb = GmsTestGlobals.getTestbed().name
        self.vrrp_ip=self.drive_data['vrrp_ip'][0]
        self.ecva_wan0=self.drive_data['ecva_wan0'][0]
        self.autovls_tgb_eth1=self.drive_data['autovls_tgb_eth1'][0]
        self.autovls_tga_eth1=self.drive_data['autovls_tga_eth1'][0]


        self.ecvb_vlan=self.drive_data['ecvb_vlan'][0]
        self.ecvb_sub_interface=self.drive_data['ecvb_sub_interface'][0]
        self.ecvb_sub_interface_vlan=self.drive_data['ecvb_sub_interface_vlan'][0]
        self.ecvb_lan0=self.drive_data['ecvb_lan0'][0]
        self.ecvb_wan0=self.drive_data['ecvb_wan0'][0]


        self.ecvc_vlan=self.drive_data['ecvc_vlan'][0]
        self.ecvc_sub_interface=self.drive_data['ecvc_sub_interface'][0]
        self.ecvc_sub_interface_vlan=self.drive_data['ecvc_sub_interface_vlan'][0]
        self.ecvc_lan0=self.drive_data['ecvc_lan0'][0]
        self.ecvc_lan1=self.drive_data['ecvc_lan1'][0]
        self.ecvc_wan0=self.drive_data['ecvc_wan0'][0]
        self.ecvc_wan1=self.drive_data['ecvc_wan1'][0]

        self.vrrp_ip_22=self.drive_data['vrrp_ip'][1]
        self.vrrp_ip_23=self.drive_data['vrrp_ip'][2]
        self.vrrp_ip_24=self.drive_data['vrrp_ip'][3]
        self.vrrp_ip_25=self.drive_data['vrrp_ip'][4]

        self.spsession_cli_shell_0 = ApplianceSession(self.sps[0])
        self.spsession_cli_shell_1 = ApplianceSession(self.sps[1])


        time.sleep(1)


    def before(self):
        pass


    def verifyInFlowsParameters(self,flows_data,arg1,arg2):
        '''
        check arg1 and arg2 in flows(parameters)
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


    def getParaValueInGeneralRoute(self,flowsdetails,para_key):
        #Get data of general route in traffic
        para_value = ""
        Simplify_data_1 = flowsdetails[0]
        for data_son in Simplify_data_1['General']['Route']:
            if para_key in data_son:
                para_value = data_son[para_key]
                return para_value


    def connectAppliance(self):
        #Reconnect appliance
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]

    def configureDeploymentLabel(self):
        depl_data = applianceGetBySp("deployment", sp=self.sps[0])
        for ifaces in depl_data["modeIfs"]:
            if ifaces["ifName"] == "lan0" and ifaces["applianceIPs"][0]["vrf"] !=0:
                self.step.genInfo("Appliances configured  with segments")
                self.step.genInfo("Going to run VRRP case on VRF")
                #Deployment page updated in suite setup for VRRP on VRF cases so skip here.
                return
        self.step.genInfo("Going to run VRRP case without VRF")
        data_ecva_deployment={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1410')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1411')),"wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"4","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr4","ifName":"lan2","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1441')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"5","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1406')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1408')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"1","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]},{"devNum":"rtr3","ifName":"wan2","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1403')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1402')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"2","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[],"dhcpFailover":{}}
        appliancePostBySp("deployment", data=data_ecva_deployment,sp=self.sps[0])

        data_ecvb_deployment={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1421')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1427')),"wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"4","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1416')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1415')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"1","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[],"dhcpFailover":{}}
        appliancePostBySp("deployment", data=data_ecvb_deployment,sp=self.sps[1])

        data_ecvc_deployment={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":True,"ecBoostBW":4000,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1422')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1427')),"wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"4","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr3","ifName":"lan1","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1436')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"","maxBW":{},"zone":0,"comment":""}]},{"devNum":"rtr2","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1434')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1431')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"1","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]},{"devNum":"rtr4","ifName":"wan1","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1439')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1438')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"2","maxBW":{"outbound":"4000"},"zone":0,"comment":""}]}],"dpRoutes":[],"dhcpFailover":{}}
        appliancePostBySp("deployment", data=data_ecvc_deployment,sp=self.sps[2])

    def configureOvelay(self):
        self.step.genStep("configure overlay named test and apply it.")
        data={"name":"test","topology":{"topologyType":1},"match":{"acl":""},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":[],"backup":[],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","boostTraffic":False,"overlayFallbackOption":3,"internetPolicy":{"policyList":["backhaul_via_overlay"]},"lanDscp":"trust-lan","wanDscp":"be","zoneId":0}
        postGmsRestSession(tail_url="gms/overlays/config", post_data=data)

        data_regions={"1":{"0":{"name":"test","id":1,"topology":{"topologyType":1,"hubs":[],"useRegions":False,"externalHubs":[]},"match":{"overlayAcl":"{\"data\":{\"Overlay_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":["1"],"backup":["2"],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","tunnelUsagePolicy":{},"boostTraffic":False,"overlayFallbackOption":"3","lanDscp":"trust-lan","wanDscp":"be","internetPolicy":{"policyList":["backhaul_via_overlay"],"localBreakout":{"primary":[],"backup":[]}},"zoneId":0}}}
        putGmsRestSession(tail_url="gms/overlays/config/regions", put_data=data_regions)

        self.step.genStep("apply overlay test on ecva,ecvb,ecvc")
        apply_test_data={"1": self.nepks}
        #apply_test_data={"1":["2.NE","0.NE","1.NE"]}
        #if compareApplianceVersion(self.spsessions[1],'8.3.1'):
        #    apply_test_data = {"1": ["2.NE", "3.NE", "1.NE"]}
        postGmsRestSession(tail_url="gms/overlays/association", post_data=apply_test_data)
        time.sleep(300)

    def get_segment_kernal_name(self,sp_app):
        time.sleep(5)
        ret = sp_app.execute("show segment names",timeout=60)
        pattern = r"(\d+)\s+(\w+)\s+\(.*?\)\s+(\w+)"
        result1 = re.findall(pattern, ret, re.MULTILINE)
        self.kernal_names = dict()
        for i in result1:
            for j in range(len(i)):
                #self.step.genInfo(i[j])
                if j == 2:
                    #self.step.genInfo("j is %s | i[j] is %s | i[j-1] is %s | i[j-2] is %s" % (j, i[j], i[j-1], i[j-2]))
                    self.kernal_names[i[j]] = [i[j-1], i[j-2]]

        if 'Red_src_0' not in list(self.kernal_names.keys()):
            pattern = r"(\d+)\s+(\w+)\s+(\w+)"
            result1 = re.findall(pattern, ret, re.MULTILINE)
            self.kernal_names = dict()
            for i in result1:
                for j in range(len(i)):
                    # self.step.genInfo(i[j])
                    if j == 2:
                        # self.step.genInfo("j is %s | i[j] is %s | i[j-1] is %s | i[j-2] is %s" % (j, i[j], i[j-1], i[j-2]))
                        self.kernal_names[i[j]] = [i[j - 1], i[j - 2]]


    def configure_overlay_apply(self):
        self.step.genStep("configure overlay named vrrp_test and apply it.")
        self.step.genStep("Remove and Delete Overlay.")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        time.sleep(60)

        self.step.genStep("configure overlay named test and apply it.")
        data = {"name": "vrrp_test", "topology": {"topologyType": 1}, "match": {"acl": ""},
                "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                "wanPorts": {"primary": ['1','2'], "backup": [], "multiCrossConnect": {}}, "bondingPolicy": 2,
                "useBackupOnBrownout": False, "trafficClass": "1", "boostTraffic": False, "overlayFallbackOption": 3,
                "internetPolicy": {"policyList": ["backhaul_via_overlay"]}, "lanDscp": "trust-lan", "wanDscp": "be",
                "zoneId": 0}
        postGmsRestSession(tail_url="gms/overlays/config", post_data=data)

        data_regions = {"1": {"0": {"name": "test", "id": 1,
                                    "topology": {"topologyType": 1, "hubs": [], "useRegions": False,
                                                 "externalHubs": []}, "match": {
                                    "overlayAcl": "{\"data\":{\"Overlay_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                                    "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                                    "wanPorts": {"primary": ["1"], "backup": ["2"], "multiCrossConnect": {}},
                                    "bondingPolicy": 2, "useBackupOnBrownout": False, "trafficClass": "1",
                                    "tunnelUsagePolicy": {}, "boostTraffic": False, "overlayFallbackOption": "3",
                                    "lanDscp": "trust-lan", "wanDscp": "be",
                                    "internetPolicy": {"policyList": ["backhaul_via_overlay","localBreakout"],
                                                       "localBreakout": {"primary": ['2'], "backup": []}},
                                    "zoneId": 0}}}
        putGmsRestSession(tail_url="gms/overlays/config/regions", put_data=data_regions)

        self.step.genStep("apply overlay test on ecva,ecvb,ecvc,ecvd")
        apply_test_data={"1":["2.NE","0.NE","1.NE","3.NE"]}

        postGmsRestSession(tail_url="gms/overlays/association", post_data=apply_test_data)
        time.sleep(300)

    def configure_vrrp(self, vrrp_ip, ifaces, priority, auth_string, group, sp):
        self.step.genStep("Configure vrrp on %s | Authentication String: %s" % (sp['name'], lab_credentials.get('vrrp_auth')))

        data_ecva = [
                        {
                            "id": 0,
                            "pkt_trace": False,
                            "adv_timer": 1,
                            "preempt": True,
                            "holddown": 10,
                            "groupId": group,
                            "auth": auth_string,
                            "desc": "",
                            "enable": "Up",
                            "priority": priority,
                            "vipaddr": vrrp_ip,
                            "interface": ifaces,
                            "mode": "",
                            "master_transitions": "",
                            "masterip": "",
                            "uptime": "",
                            "vipowner": False,
                            "vmac": ""
                        }
                     ]

        if vrrp_ip in self.vrrp_broadcast_ip:
            self.step.genInfo("Tyring to configure broadcast IP as vrrp ip")
            try:
                ret = appliancePostBySp("vrrp", data_ecva, sp)
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
            finally:
                assert_true("HTTP Error 400: Bad Request" in ret)
        elif vrrp_ip in self.vrrp_diff_subnet_ip:
            self.step.genInfo("Tyring to configure Different subnet IP as vrrp ip")
            try:
                ret = appliancePostBySp("vrrp", data_ecva, sp)
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
            finally:
                assert_true("HTTP Error 400: Bad Request" in ret)
        else:
            self.step.genInfo("Tyring to configure vrrp with correct vrrp ip")
            ret = appliancePostBySp("vrrp", data_ecva, sp)
            assert_equal("Set successful.", ret['value'])
        time.sleep(60)

    def delete_vrrp(self,sp):
        self.step.genStep("Delete vrrp on %s | Authentication String: %s" % (sp['name'], lab_credentials.get('vrrp_auth')))
        data_ecva = []
        self.step.genInfo("Tyring to Delete vrrp ")
        ret = appliancePostBySp("vrrp", data_ecva, sp)
        assert_equal("Set successful.", ret['value'])
        time.sleep(60)

    def verify_vrrp_self_ping(self,dst_app,self_ip,priority):
        self.step.genStep("Verify that with equal Priority the first configured appliance(ecvA) becomes the master")
        content_ecva_2 = applianceGetBySp("vrrp", sp=self.sps[0])[0]
        assert_equal(content_ecva_2['mode'], "master")

        self.step.genStep("Verify that VRRP Master sends out Gratuitous ARP to the LAN hosts to inform ")

        tcpdump_ecva = dst_app.execute("tcpdump -i lan0 -vvv",timeout=60)

        self.step.genStep("a.IP header TTL value should be 255")
        assert_true("ttl 255" in tcpdump_ecva)

        self.step.genStep("b.Protocol field in IP header should be 112 (VRRP)")
        assert_true("VRRP (112)" in tcpdump_ecva)

        self.step.genStep("c.IP Source should be LAN0 address of ECV-A")
        assert_true(self_ip in tcpdump_ecva)

        self.step.genStep("e.VRRP Protocol Version: 2")
        assert_true("VRRPv2" in tcpdump_ecva)

        self.step.genStep("g.Virtual Router ID: 1")
        assert_true("vrid 1" in tcpdump_ecva)

        self.step.genStep("h.Priority: %s" % priority)
        assert_true(priority in tcpdump_ecva)

        self.step.genStep("i.Auth Type: authtype simple")
        assert_true("authtype simple" in tcpdump_ecva)

        self.step.genStep("j.Advertisement Interval: 1")
        assert_true("intvl 1s" in tcpdump_ecva)

        self.step.genStep("k.IP address")
        assert_true(self.vrrp_ip[0] in tcpdump_ecva)

        self.step.genStep(lab_credentials.get('vrrp_auth'))
        assert_true(self.auth_string[0] in tcpdump_ecva)

        time.sleep(10)

        dst_app.close()
        self.connectAppliance()


    def verify_vrrp(self, src , dst_appliance):

        content_ecva_2 = applianceGetBySp("vrrp", sp=self.sps[0])[0]
        content_ecvb_2 = applianceGetBySp("vrrp", sp=self.sps[1])[0]
        mode_ecva_2 = content_ecva_2['mode']
        mode_ecvb_2 = content_ecvb_2['mode']

        self.step.genStep("From  %s  ping the VRRP IP" % (src['name']))
        src['tgsess'].execute("ping %s &" % (self.vrrp_ip[0]))
        time.sleep(15)

        self.step.genStep("Verify that %s [Master] responds to ICMP request " % dst_appliance.hostname )
        tunb1 = dst_appliance.execute("tunbug l2",timeout=60)
        time.sleep(35)
        # verify before and after values
        tunb11 = dst_appliance.execute("tunbug l2",timeout=60)

        try:
            assert_equal(tunb1, tunb11)
        except:
            if self.segment_used == 'Default':
                icmpdump = self.spsession['autofeat1-ecvc'].execute("tcpdump -i lan0 icmp",timeout=60)
                assert_true(self.vrrp_ip[0] in icmpdump)
                assert_true("ICMP echo reply" in icmpdump)
                time.sleep(5)
            else:
                icmpdump = dst_appliance.execute("tcpdump -i %s icmp" % self.kernal_names[self.segment_used][0],timeout=60)  # hardcode remove
                assert_true(self.vrrp_ip[0] in icmpdump)
                assert_true("ICMP echo reply" in icmpdump)
                time.sleep(5)
        finally:
            src['tgsess'].execute("ps -aef | grep \"ping %s\"| awk '{print $2}' | xargs kill -9" % (self.vrrp_ip[0]))
            time.sleep(10)
            dst_appliance.close()
            self.connectAppliance()

    def verify_vrf_route_table(self, dst_appliance,seg):

        applianceCliToShell(dst_appliance)
        #execute the ip route command and validate
        if int(self.kernal_names[seg][1]) < int(10):
            ret=dst_appliance.execute("ip route show table 10000%s" %
                                  self.kernal_names[seg][1],timeout=60)
        else:
            ret = dst_appliance.execute("ip route show table 1000%s" %
                                        self.kernal_names[seg][1],timeout=60)
        assert_true(self.vrrp_ip[0] in ret)
        applianceShellToCli(dst_appliance)
        dst_appliance.close()
        self.connectAppliance()


    def verify_vrrp_appliance(self,dst_app,priority,group,state=None):

        self.step.genStep("Monitor the VRRP page from UP on ECVa and from CLI with show vrrp command")
        time.sleep(5)
        data_vrrp = dst_app.execute("show vrrp",timeout=60)
        assert_true("Group "+group in data_vrrp)
        assert_true("Priority (configured)     : "+priority in data_vrrp)
        assert_true("Current Priority          : "+priority in data_vrrp)
        if state:
            assert_true("Current State             : " + state in data_vrrp)
        dst_app.close()
        self.connectAppliance()

    def validate_flow(self, src_seg, dst_seg):
        """

        :param segment:
        :return:
        """
        seg = []
        for i in src_seg, dst_seg:
            seg_id = self.get_segment_id(segment=i)
            seg.append(i + " (" + str(seg_id) + ")")
        expected_flow_details_sp2 = [ #ecvA
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Source Segment',
                 'value': seg[0]
                 },
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Dest Segment',
                 'value': seg[1]
                 },
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Protocol',
                 'value': "icmp"  # icmp
                 }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tgc['datapath_ip'], dst_ip=self.vrrp_ip[0], sp=self.sps[0],
                                          port=0,multiple_details=True, expected_flow_details=expected_flow_details_sp2))


    def SystemVxoaVRRPVrfExtendedTemp(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep("delete tunnels")
            #deleteTunnel(self.spsessions)

            self.step.genStep("delete vrrp on ecvb,ecvc")
            #appliancePostBySp("vrrp",data=[], sp=self.sps[1])
            #appliancePostBySp("vrrp",data=[], sp=self.sps[2])

            self.tga['tgsess'].execute("killall -9 ping")
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def config_vlan_on_tg(self, config = True):
        if config:
            self.step.genInfo("config vlan on Tg eth1 and add ip ")
            self.tga['tgsess'].execute("vconfig add eth1 %s" % self.vlan_id[0])
            self.tga['tgsess'].execute("ifconfig eth1.%s %s/24" % (self.vlan_id[0], self.vlan_id[1]))
        else:
            self.step.genInfo("Delete vlan on Tg eth1 ")
            self.tga['tgsess'].execute("vconfig rem eth1.%s " % self.vlan_id[0])

    def config_vmac(self,sp,config=True):
        if config:
            self.step.genInfo("config vrrp vmac on appliance using cli --> vrrp vmac enable")
            sp.execute("vrrp vmac enable")
        else:
            self.step.genInfo("disable vrrp vmac on appliance using cli --> vrrp vmac disable")
            sp.execute("vrrp vmac disable")
        time.sleep(10)

    def verify_vmac(self,sp):
        self.step.genInfo("verify if vmac is configured on appliance")
        result = sp.execute("show vrrp ")
        time.sleep(10)
        assert_true(self.vmac_bit_small+self.vrrp_group_sub_int[0] in result)

    def arp_ping_from_tg(self):
        self.step.genInfo("ping arp packets from TG to VRRP Virtual IP address")
        result = self.tga['tgsess'].execute("arping %s -c %s" % (self.vrrp_ip[1] , self.count))
        self.step.genInfo("ping arp packets Result is %s \n" %result)
        assert_true("Received "+self.count+" response(s)" in result)
        assert_true(self.vmac_bit+self.vrrp_group_sub_int[0] in result)
        assert_true(self.vrrp_ip[1] in result)

    def verify_vmac_on_shell(self,dst_appliance,expected=True):

        applianceCliToShell(dst_appliance)
        result=dst_appliance.execute("ip link show lan0.%s" %self.vlan_id[0])
        self.step.genInfo(" ip link show command output is \n\n %s " %result)
        if expected:
            self.step.genInfo("verify if vmac is configured on appliance shell using-->  ip link show - command")
            assert_true(self.vmac_bit_small + self.vrrp_group_sub_int[0] in result)
        else:
            self.step.genInfo("verify if vmac is NOT configured on appliance shell using-->  ip link show - command")
            assert_false(self.vmac_bit_small + self.vrrp_group_sub_int[0] in result)
        applianceShellToCli(dst_appliance)
        # dst_appliance.close()
        # self.connectAppliance()

    def configureSubInterfaceOnAppliance(self, interface_name=None, vlanIdStart=100,
                                           sp=None,ip=None):
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, sp)
        self.step.genInfo("configuring sub interfaces")
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                subInterface_data = {}
                subInterface_data["ip"] = ip
                subInterface_data["mask"] = 24
                subInterface_data["vlan"] = vlanIdStart
                subInterface_data["subif"] = None
                subInterface_data["wanNexthop"] = ""
                subInterface_data["wanSide"] = False if interface_name.startswith("lan") else True
                subInterface_data["lanSide"] = False if interface_name.startswith("wan") else True
                subInterface_data["dhcp"] = False
                subInterface_data["harden"]= 0
                subInterface_data["zone"] = 0
                subInterface_data["behindNAT"] = "none"
                subInterface_data["label"] = ""
                subInterface_data["maxBW"] = {}
                self.step.genInfo(subInterface_data)
                mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)

    def restore_deployment(self,sp,json_data):
        self.step.genInfo("restoring deployment page with following json data --\n\n "%json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, sp)

    def configure_vrrp_sub_intf(self, vrrp_ip, ifaces, priority, group, sp):
        self.step.genStep("Configure vrrp on %s " % (sp['name']))

        data_ecva = [
                      {
                        "id":0,
                        "adv_timer": 1,
                        "auth": "",
                        "desc": "",
                        "enable": "Up",
                        "groupId": int(group),
                        "holddown": 10,
                        "interface": ifaces,
                        "pkt_trace": True,
                        "preempt": True,
                        "priority": int(priority),
                        "vipaddr": vrrp_ip
                      }
                    ]

        if vrrp_ip in self.vrrp_broadcast_ip:
            self.step.genInfo("Tyring to configure broadcast IP as vrrp ip")
            try:
                ret = appliancePostBySp("vrrp", data_ecva, sp)
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
            finally:
                assert_true("HTTP Error 400: Bad Request" in ret)
        elif vrrp_ip in self.vrrp_diff_subnet_ip:
            self.step.genInfo("Tyring to configure Different subnet IP as vrrp ip")
            try:
                ret = appliancePostBySp("vrrp", data_ecva, sp)
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
            finally:
                assert_true("HTTP Error 400: Bad Request" in ret)
        else:
            self.step.genInfo("Tyring to configure vrrp with correct vrrp ip")
            ret = appliancePostBySp("vrrp", data_ecva, sp)
            assert_equal("Set successful.", ret['value'])
        time.sleep(60)

    def verify_arp_entries(self,appliance, ip, mac, iface):
        """

        """
        self.step.genStep("verify ARP entries from CLI with show neighbor command")
        time.sleep(5)
        data_vrrp = appliance.execute("show neighbor",timeout=60)
        assert_true(re.search(f"{ip}.*{mac}.*{iface}", data_vrrp), f"verification of arp entry failed for ip {ip} and mac {mac} and {iface}")
        #appliance.close()
        #self.connectAppliance()