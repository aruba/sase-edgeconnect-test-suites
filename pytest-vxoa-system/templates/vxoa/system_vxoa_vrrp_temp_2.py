from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import session
import re
import time
import copy
import lab_credentials

from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
class SystemVxoaVRRPTemp_2(SystemVxoaVRFTemp):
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
        self.nepk1 = [app['nePk'] for app in self.appliances if app['hostName'] == self.sps[0]['name']][0]
        self.nepk2 = [app['nePk'] for app in self.appliances if app['hostName'] == self.sps[1]['name']][0]
        self.nepk3 = [app['nePk'] for app in self.appliances if app['hostName'] == self.sps[2]['name']][0]
        self.nepks = [self.nepk1, self.nepk2, self.nepk3]
        # self.nepks = [x['nePk'] for x in
        #                        [x for x in self.appliances  if x['hostName'] in ['autovls-ecva', 'autovls-ecvb','autovls-ecvc']]]
        #self.nepks = [app['nePk'] for app in self.appliances]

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

        self.init()

    def before(self):
        pass

    def get_app_alarms(self, sp):
        return applianceGetBySp(RestURL.ALARM, sp)

    def delete_app_alarm(self, sp, seq_id_list=[]):
        data = {"sequenceIds": seq_id_list}
        appliancePostBySp(RestURL.ALARM_CLEARANCE, data, sp)

    def clear_app_alarm(self, sp):
        self.step.genStep("Clear the alarm on {}".format(sp['name']))
        alarm_json_data = self.get_app_alarms(sp)
        seq_ids = []
        for alarm in alarm_json_data['outstanding']:
            seq_ids.append(alarm['sequenceId'])
        self.step.genInfo(seq_ids)
        self.delete_app_alarm(sp, seq_ids)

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
        self.sps_name = ['autovls-ecva', 'autovls-ecvb', 'autovls-ecvc']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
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
        overlay_id = postGmsRestSession(tail_url=GmsRestURL.GMS_OVERLAYS_CONFIG, post_data=data)

        data_regions={"1":{"0":{"name":"test","id":1,"topology":{"topologyType":1,"hubs":[],"useRegions":False,"externalHubs":[]},"match":{"overlayAcl":"{\"data\":{\"Overlay_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":["1"],"backup":["2"],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","tunnelUsagePolicy":{},"boostTraffic":False,"overlayFallbackOption":"3","lanDscp":"trust-lan","wanDscp":"be","internetPolicy":{"policyList":["backhaul_via_overlay"],"localBreakout":{"primary":[],"backup":[]}},"zoneId":0}}}
        putGmsRestSession(tail_url=GmsRestURL.GMS_OVERLAYS_CONFIG_REGION, put_data=data_regions)

        time.sleep(10)
        self.step.genStep("apply overlay test on ecva,ecvb,ecvc")
        apply_test_data={"1": self.nepks}
        #apply_test_data={"1":["2.NE","0.NE","1.NE"]}
        #if compareApplianceVersion(self.spsessions[1],'8.3.1'):
        #    apply_test_data = {"1": ["2.NE", "3.NE", "1.NE"]}
        apply_test_data = [{"nePk": self.nepks[0], "overlayId": overlay_id},
                           {"nePk": self.nepks[1], "overlayId": overlay_id},
                           {"nePk": self.nepks[2], "overlayId": overlay_id}]
        postGmsRestSession(tail_url="gms/overlays/association", post_data=apply_test_data)
        time.sleep(300)

    def configIPSLA(self,json_data,nepk):
        ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % nepk, {})
        self.step.genStep("Remove all IPSLA by GMS Response: %s" % ret)

        ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % nepk, json_data)
        self.step.genStep("Create IPSLA by GMS Response: %s" % ret)


    def checkIPSLAStateUp(self, loop=30):
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status to be Up' % i)
            status = self.getIPTrackingStatus()
            if status['Oper Status'] == 'Up':
                self.step.genStep("Oper Status Up ")
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not Up over 30 times.")
    def getIPTrackingStatus(self):
        sess = self.spsessions[1]
        response = sess.execute("show ip-tracking manager")
        lines = response.splitlines()
        status = {}
        for line in lines:
            if ":" in line:
                fields_array = line.split(':')
                status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()
        return status

    def config_vrrp(self,prio,vrrp_ip,sps,advtimer=1,auth=None,groupId="1"):
        """Configure vrrp on appliance"""
        if auth is None:
            auth = lab_credentials.get('vrrp_auth')
        data_ecv = [{
            "pkt_trace": False,
            "adv_timer": advtimer,
            "preempt": True,
            "holddown": 10,
            "groupId": groupId,
            "auth": auth,
            "desc": "",
            "enable": "Up",
            "priority": prio,
            "version": "2",
            "vipaddr": vrrp_ip,
            "interface": "lan0",
            "mode": "",
            "master_transitions": "",
            "masterip": "",
            "uptime": "",
            "vipowner": False,
            "vmac": ""
        }]
        self.step.genInfo("vrrp data : {}".format(data_ecv))
        appliancePostBySp("vrrp", data_ecv, sp=sps)

    def systemVxoaVRRPTemp_2(self):
        self.step.genStep("configure label for deployment on ecva,ecvb,ecvc.")
        self.step.genStep("################### CREATE AND APPLY BIO - 1 UNDERLAY TUNNEL #############################")
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,"
                                       "\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO()
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)
        self.configIPSLA(self.ipsla_data,self.nepks[1])
        self.checkIPSLAStateUp()
        self.configIPSLA(self.ipsla_data,self.nepks[1])
        self.checkIPSLAStateUp()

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
