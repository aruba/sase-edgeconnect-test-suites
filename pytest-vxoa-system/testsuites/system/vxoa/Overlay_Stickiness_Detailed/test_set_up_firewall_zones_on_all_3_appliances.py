import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance
import appliancehelper
import urllib.request, urllib.error, urllib.parse
import json
import copy
import time
import re
from api.common.globals import ApMgmGlobals
import logging
logger=logging.getLogger(__name__)

import ssl
ssl._create_default_https_context = ssl._create_unverified_context


pytestmark = [
    pytest.mark.systemtest_vxoa_test,
    pytest.mark.Overlay_Stickiness_Detailed,
    pytest.mark.test_set_up_firewall_zones_on_all_3_appliances
]
class TestSetUpFirewallZonesOnAll3Appliances(SystemVxoaVerifyFlowIsEnforcedTemp,TestCase):
    """
    testcase-24
    author:wwei
    Set Up firewall zones on all 3 appliances. Create a Deny trust zone on Hub and apply it on all hub LAN interfaces.
    The spoke A and spoke B sshould have a trust Zone that allows trust to trust Zone.
    The spoke Trust Zones should be denied to Hub in both directions.Verify that the flow is getting enforced  on the same overlay from the source spoke appliance A to spoke appliance B through hub appliance,

    """


    def test_TestSetUpFireWallZonesOnAll3Appliances(self):
        pingAbort(src_tg=self.tgb1)

        self.step.genStep("configure a route on offshore6vxa")
        routes_configured_data = {"prefix": {("0.0.0.0/0"): {"advert": True, "advert_bgp": False, "advert_ospf": False,
                                                           "nhop": {("0.0.0.0"): {"interface": {
                                                               "default": {"dir": "ANY", "metric": "30"}}}}}}}
        appliancePost("subnets3/configured", routes_configured_data)
        self.configureRoutes()

        gmsrest = GmsRest()
        gmsrest.pushLabels()
        time.sleep(10)

        self.step.genStep("configure labels on deployment.")
        self.configLablesOnDeployment()
        self.configureLocallanLocalwan()

        act_version = GmsTestGlobals.getGMSVersion()

        self.step.genStep("configure WAN_OL1,WAN_OL2,LAN on firewall zone.")
        zone_data={"7":{"name":"WAN_OL1"},"8":{"name":"WAN_OL2"},"9":{"name":"LAN"}}
        postGmsRestSession(tail_url="zones?deleteDependencies=true", post_data=zone_data)
        time.sleep(60)

        self.step.genStep("configure LAN zone on lan interfaces for offshore6vxa,vxb,vxd")
        vxa_lan_data={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":False,"ecBoostBW":0,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1190')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"5","maxBW":{},"zone":9,"comment":"","dhcpd":{"type":"none","server":{"prefix":("0.0.0.0/0"),"ipStart":("0.0.0.0"),"ipEnd":("0.0.0.0"),"gw":[],"dns":[],"ntpd":[],"netbios":[],"netbiosNodeType":"H","maxLease":172800,"defaultLease":86400,"options":{},"host":{},"failover":False},"relay":{"dhcpserver":[(lab_credentials.get('ip_1187'))],"option82":True,"option82_policy":"append"}}}]},{"devNum":"rtr2","ifName":"lan1","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1196')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"5","maxBW":{},"zone":9,"comment":""}]},{"devNum":"rtr3","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1188')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1187')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"1","maxBW":{"outbound":"2000"},"zone":0,"comment":""}]},{"devNum":"rtr4","ifName":"wan1","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1194')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1193')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"2","maxBW":{"outbound":"2000"},"zone":0,"comment":""}]}]}
        #appliancePost("deployment",vxa_lan_data)
        appliancePostBySp("deployment", vxa_lan_data, self.sps[0])


        vxb_lan_data={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":False,"ecBoostBW":0,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1206')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"5","maxBW":{},"zone":9,"comment":""}]},{"devNum":"rtr2","ifName":"lan1","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1211')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"5","maxBW":{},"zone":9,"comment":""}]},{"devNum":"rtr3","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1203')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1202')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"1","maxBW":{"outbound":"2000"},"zone":0,"comment":""}]},{"devNum":"rtr4","ifName":"wan1","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1209')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1208')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"2","maxBW":{"outbound":"2000"},"zone":0,"comment":""}]}]}
        appliancePostBySp("deployment",vxb_lan_data,self.sps[1])

        vxd_lan_data={"sysConfig":{"mode":"router","bonding":False,"tenG":False,"maxBW":"4000","maxInBWEnabled":False,"maxInBW":"","useMgmt0":False,"propagateLinkDown":False,"singleBridge":False,"inline":True,"license":{"ecMini":False,"ecPlus":False,"ecBoost":False,"ecBoostBW":0,"ecTier":"","ecTierBW":0},"haIf":""},"modeIfs":[{"devNum":"rtr1","ifName":"lan0","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1214')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"5","maxBW":{},"zone":9,"comment":""}]},{"devNum":"rtr2","ifName":"lan1","ifSide":"lan","applianceIPs":[{"ip":(lab_credentials.get('ip_1216')),"mask":"24","subif":"","wanNexthop":"","wanSide":False,"lanSide":True,"dhcp":False,"harden":0,"behindNAT":"none","label":"5","maxBW":{},"zone":9,"comment":""}]},{"devNum":"rtr3","ifName":"wan0","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1204')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1202')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"1","maxBW":{"outbound":"2000"},"zone":0,"comment":""}]},{"devNum":"rtr4","ifName":"wan1","ifSide":"wan","applianceIPs":[{"ip":(lab_credentials.get('ip_1210')),"mask":"24","subif":"","wanNexthop":(lab_credentials.get('ip_1208')),"wanSide":True,"lanSide":False,"dhcp":False,"harden":0,"behindNAT":"none","label":"2","maxBW":{"outbound":"2000"},"zone":0,"comment":""}]}]}
        appliancePostBySp("deployment",vxd_lan_data,self.sps[3])


        self.step.genStep("configure offshore6-ecva as hub")
        postGmsRestSession(tail_url="appliance/networkRoleAndSite?nePk="+self.nepk['offshore6-ecva'], post_data={"id": self.nepk['offshore6-ecva'], "networkRole": 1})
        time.sleep(10)
        self.step.genStep("configure overlay named Overlay1")
        Overlay_1_data={"name":"Overlay1","topology":{"topologyType":1},"match":{"acl":""},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":[],"backup":[],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","boostTraffic":False,"overlayFallbackOption":3,"internetPolicy":{"policyList":["backhaul_via_overlay"]},"lanDscp":"trust-lan","wanDscp":"be","zoneId":0}
        postGmsRestSession(tail_url="gms/overlays/config", post_data=Overlay_1_data)
        time.sleep(10)

        Overlay_1_data2={"1":{"0":{"name":"Overlay1","id":1,"topology":{"topologyType":2,"hubs":[],"useRegions":False},"match":{"overlayAcl":"{\"data\":{\"Overlay_Overlay1\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":["1"],"backup":[],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","tunnelUsagePolicy":{},"boostTraffic":False,"overlayFallbackOption":"3","lanDscp":"trust-lan","wanDscp":"be","internetPolicy":{"policyList":["backhaul_via_overlay"],"localBreakout":{"primary":[],"backup":[]}},"zoneId":7}}}
        putGmsRestSession(tail_url="gms/overlays/config/regions", put_data=Overlay_1_data2)
        time.sleep(10)


        self.step.genStep("apply overlay Overlay_1 on vxa,vxb,vxd")
        #apply_overlay_data_1={"1":[self.nepk['offshore6-ecva'],self.nepk['offshore6-ecvb'],self.nepk['offshore6-ecvd']]}
        apply_overlay_data_1 = [
            {"nePk": self.nepk['offshore6-ecva'], "overlayId": "1"},
            {"nePk": self.nepk['offshore6-ecvb'], "overlayId": "1"},
            {"nePk": self.nepk['offshore6-ecvd'], "overlayId": "1"}
        ]
        postGmsRestSession(tail_url="gms/overlays/association", post_data=apply_overlay_data_1)
        time.sleep(90)


        self.step.genStep("configure overlay named Overlay2")
        Overlay_2_data={"name":"Overlay2","topology":{"topologyType":1},"match":{"acl":""},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":[],"backup":[],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","boostTraffic":False,"overlayFallbackOption":3,"internetPolicy":{"policyList":["backhaul_via_overlay"]},"lanDscp":"trust-lan","wanDscp":"be","zoneId":0}
        postGmsRestSession(tail_url="gms/overlays/config", post_data=Overlay_2_data)
        time.sleep(10)

        Overlay_2_data2={"2":{"0":{"name":"Overlay2","id":2,"topology":{"topologyType":2,"hubs":[],"useRegions":False},"match":{"overlayAcl":"{\"data\":{\"Overlay_Overlay2\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":["1"],"backup":[],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","tunnelUsagePolicy":{},"boostTraffic":False,"overlayFallbackOption":"3","lanDscp":"trust-lan","wanDscp":"be","internetPolicy":{"policyList":["backhaul_via_overlay"],"localBreakout":{"primary":[],"backup":[]}},"zoneId":8}}}
        putGmsRestSession(tail_url="gms/overlays/config/regions", put_data=Overlay_2_data2)
        time.sleep(10)


        self.step.genStep("apply overlay Overlay_2 on vxa,vxb,vxd")
        # apply_overlay_data_2={"2":[self.nepk['offshore6-ecva'],self.nepk['offshore6-ecvb'],self.nepk['offshore6-ecvd']]}
        apply_overlay_data_2 = [{"nePk":self.nepk['offshore6-ecva'],"overlayId":"2"},
                                {"nePk":self.nepk['offshore6-ecvb'],"overlayId":"2"},
                                {"nePk":self.nepk['offshore6-ecvd'],"overlayId":"2"}]
        postGmsRestSession(tail_url="gms/overlays/association", post_data=apply_overlay_data_2)
        time.sleep(100)

        self.step.genStep("Security Policies:offshore6vxb-Allow bidirectional between WAN_OL1 and LAN, WAN_OL2 and LAN ")
        #securityMaps_data={"data":{"map1":{"7_9":{"prio":{"10":{"match":{"acl":""},"misc":{"rule":"enable","logging":"disable","logging_priority":0},"comment":"","gms_marked":False,"set":{"action":"allow"}},"65535":{"match":{"acl":""},"misc":{"rule":"enable","logging":"disable","logging_priority":0},"comment":"","gms_marked":False,"set":{"action":"deny"}}}},"9_7":{"prio":{"10":{"match":{"acl":""},"misc":{"rule":"enable","logging":"disable","logging_priority":0},"comment":"","gms_marked":False,"set":{"action":"allow"}},"65535":{"match":{"acl":""},"misc":{"rule":"enable","logging":"disable","logging_priority":0},"comment":"","gms_marked":False,"set":{"action":"deny"}}}},"9_8":{"prio":{"10":{"match":{"acl":""},"misc":{"rule":"enable","logging":"disable","logging_priority":0},"comment":"","gms_marked":False,"set":{"action":"allow"}},"65535":{"match":{"acl":""},"misc":{"rule":"enable","logging":"disable","logging_priority":0},"comment":"","gms_marked":False,"set":{"action":"deny"}}}},"8_9":{"prio":{"10":{"match":{"acl":""},"misc":{"rule":"enable","logging":"disable","logging_priority":0},"comment":"","gms_marked":False,"set":{"action":"allow"}},"65535":{"match":{"acl":""},"misc":{"rule":"enable","logging":"disable","logging_priority":0},"comment":"","gms_marked":False,"set":{"action":"deny"}}}}}},"options":{"merge":False,"templateApply":False}}
        #new change after 8.3.1 -->security policy had to be changed due to ping fail
        securityMaps_data={"data":{"map1": {"7_9": {"prio": {"10": {"comment": "","gms_marked": False,"match": {"acl": ""},"misc": {"rule": "enable","logging": "disable","logging_priority": "0"},"set": {"action": "allow"}},"65535": {"comment": "","gms_marked": False,"match": {"acl": ""},"misc": {"rule": "enable","logging": "disable","logging_priority": "0"},"set": {"action": "deny"}}}},"8_7": {"prio": {"65535": {"comment": "","gms_marked": False,"match": {"acl": ""}, "misc": {"rule": "enable","logging": "disable","logging_priority": "0"},"set": {"action": "deny"}}}},"8_9": {"prio": {"10": { "comment": "","gms_marked": False,"match": {"acl": ""},"misc": {"rule": "enable","logging": "disable","logging_priority": "0"},"set": {"action": "allow"}},"65535": {"comment": "","gms_marked": False,"match": {"acl": ""},"misc": {"rule": "enable","logging": "disable","logging_priority": "0"},"set": {"action": "deny"}} }},"9_7": {"prio": {"10": {"comment": "","gms_marked": False,"match": {"acl": ""},"misc": {"rule": "enable","logging": "disable","logging_priority": "0"},"set": {"action": "allow"}},"65535": {"comment": "","gms_marked": False,"match": {"acl": ""},"misc": {"rule": "enable","logging": "disable","logging_priority": "0"},"set": {"action": "deny"}}}},"9_8": {"prio": {"10": {"comment": "","gms_marked": False,"match": {"acl": ""},"misc": {"rule": "enable","logging": "disable","logging_priority": "0"},"set": {"action": "allow"}},"65535": {"comment": "","gms_marked": False,"match": {"acl": ""},"misc": {"rule": "enable","logging": "disable","logging_priority": "0"},"set": {"action": "deny"}}}}}}}


        #postGmsRestSession(tail_url="appliance/rest/1.NE/securityMaps", post_data=securityMaps_data)
        #appliancePost(tail_url="securityMaps", post_data=securityMaps_data)
        appliancePostBySp("securityMaps", securityMaps_data, self.sps[1])
        time.sleep(30)

        info = self.spsessions[0].execute("show tunnel")

        self.step.genStep("Make sure enforce overlay is disabled on Hub")
        self.spsessions[0].execute("system enforce-overlay disable")
        time.sleep(10)

        self.step.genStep("Make sure that ping from tgb1 to tgd1 is successful.")
        pinging(src_tg=self.tgb1, dst_tg=self.tgd1)
        time.sleep(35)
        self.step.genStep("get icmp flows")
        flows_2 = applianceGet("flows?filter=all&uptime=anytime&bytes=total")
        logger.info(flows_2)
        flowsdetails_2= self.verifySaasUserdefinedAppInFlowsParameters(flows_2, arg1='to_offshore6-ecvd_Overlay1',arg2='Icmp')
        id=flowsdetails_2[0]
        seq=flowsdetails_2[1]
        flows_details_ex_2=applianceGet("flowDetails2/?id=%s&seq=%s"%(id,seq))
        tx_action_2 = self.getParaValueInGeneralRoute(flows_details_ex_2, para_key='Tx Action')

        self.step.genStep("rx_action_2:%s" % (tx_action_2))
        assert_true('to_offshore6-ecvd_Overlay1' in tx_action_2)

        pingAbort(src_tg=self.tgb1)
        time.sleep(5)
        self.spsessions[0].execute("active-flows reset-all")
        time.sleep(10)

        self.step.genStep("Make sure that Overlay Stickiness is enabled on HUB.")
        self.spsessions[0].execute("system enforce-overlay enable")
        time.sleep(10)

        self.step.genStep("Make sure that ping from tgb1 to tgd1 is successful.")
        pinging(src_tg=self.tgb1, dst_tg=self.tgd1)
        time.sleep(20)
        self.step.genStep("get icmp flows")
        flows_3 = applianceGet("flows?filter=all&uptime=anytime&bytes=total")

        flowsdetails_3= self.verifySaasUserdefinedAppInFlowsParameters(flows_3, arg1='to_offshore6-ecvd_Overlay1',arg2='Icmp')
        id=flowsdetails_3[0]
        seq=flowsdetails_3[1]
        flows_details_ex_3=applianceGet("flowDetails2/?id=%s&seq=%s"%(id,seq))
        tx_action_3 = self.getParaValueInGeneralRoute(flows_details_ex_3, para_key='Tx Action')


        self.step.genStep("tx_action_3:%s" % (tx_action_3))
        assert_true('to_offshore6-ecvd_Overlay1' in tx_action_3)

        pingAbort(src_tg=self.tgb1)
        time.sleep(5)
        self.spsessions[0].execute("active-flows reset-all")
        time.sleep(10)




    def tearDown(self):
        try:
            self.step.genStep("Delete a route on offshore6vxa.")
            routes_configured_data={"prefix":{}}
            appliancePost("subnets3/configured", routes_configured_data)

            self.step.genStep("Delete overlay.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()

            self.step.genStep("Delete offshore6vxa as hub")
            post_data = {"id": self.nepk['offshore6-ecva'], "networkRole": 0}
            postGmsRestSession("appliance/networkRoleAndSite?nePk="+self.nepk['offshore6-ecva'], post_data)

            self.step.genStep("configure WAN_OL1,WAN_OL2,LAN on firewall zone.")
            zone_data={}
            postGmsRestSession(tail_url="zones?deleteDependencies=true", post_data=zone_data)

            pingAbort(src_tg=self.tgb1)

            self.spsessions[0].execute("active-flows reset-all")
            time.sleep(10)

            self.step.genStep("Make sure that Overlay Stickiness is enabled on HUB.")
            self.spsessions[0].execute("system enforce-overlay enable")
            time.sleep(10)

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)












