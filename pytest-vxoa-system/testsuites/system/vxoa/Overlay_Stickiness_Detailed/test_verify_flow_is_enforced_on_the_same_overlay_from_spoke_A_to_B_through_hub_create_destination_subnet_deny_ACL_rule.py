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
    pytest.mark.Overlay_Stickiness_Detailed
]
class TestVerifyFlowIsEnforcedOnTheSameOverlayFromSpokeAToBThroughHubCreateDestinationSubnetDenyAclRule(SystemVxoaVerifyFlowIsEnforcedTemp,TestCase):
    """
    testcase-12
    Verify that the flow is getting enforced  on the same overlay from the source spoke appliance A to spoke appliance B through hub appliance, Create a Destination subnet deny ACL rule  for the appliance B LAN side network on the hub
    author:wwei
    """


    def test_TestVerifyFlowIsEnforcedOnTheSameOverlayFromSpokeAToBThroughHubCreateDestinationSubnetDenyAclRule(self):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep("Delete all route policies.")
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))


        self.step.genStep("configure a route on offshore6vxa")
        routes_configured_data = {"prefix": {"0.0.0.0/0": {"advert": True, "advert_bgp": False, "advert_ospf": False,
                                                           "nhop": {"0.0.0.0": {"interface": {
                                                               "default": {"dir": "ANY", "metric": "30"}}}}}}}
        appliancePost("subnets3/configured", routes_configured_data)

        self.step.genStep("configure offshore6-ecva as hub")
        postGmsRestSession(tail_url="appliance/networkRoleAndSite?nePk="+self.nepk['offshore6-ecva'], post_data={"id": self.nepk['offshore6-ecva'], "networkRole": 1})

        gmsrest = GmsRest()
        gmsrest.pushLabels()
        time.sleep(10)
        self.step.genStep("configure labels on deployment.")
        self.configLablesOnDeployment()
        self.configureRoutes()

        self.step.genStep("Make sure enforce overlay is disabled on Hub")
        self.spsessions[0].execute("system enforce-overlay disable")
        time.sleep(10)

        self.step.genStep("Create an ACL deny_to_spoke 110 on hub with the only change of ACL matching entry to any source to destination of spoke2 LAN subnet")
        offshore6vxb_subnet = self.drive_data["offshore6-ecvb_subnet"][0]
        offshore6vxd_subnet = self.drive_data["offshore6-ecvd_subnet"][0]

        acls_data={"data":{"AnyTraffic":{"entry":{"10":{"comment":"","permit":True}}},"deny_to_spoke":{"entry":{"110":{"dst_ip":offshore6vxd_subnet,"comment":"","permit":True}}}},"options":{"merge":False,"delDependent":True}}
        appliancePostBySp(tail_url="acls", data=acls_data, sp=self.sps[0])
        time.sleep(20)

        self.step.genStep("Create a route policy on hub with priority of 100 and use deny_to_spoke acl to drop the traffic.")
        routeMaps_data={"data":{"map1":{"prio":{"100":{"comment":"","set":{"0":{"down_action":"pass-through","auto_overlay":0,"drop_ena":True,"auto_ena":False,"passthru_ena":False,"passthru_shape_ena":True,"tun_pri":"","peer":"","auto_mod":"default","auto_prefif":"none"}},"match":{"0":{"acl":"deny_to_spoke"}}},"65535":{"comment":"","set":{"0":{"down_action":"pass-through","auto_overlay":0,"drop_ena":False,"auto_ena":True,"passthru_ena":False,"passthru_shape_ena":True,"tun_pri":"","peer":"","auto_mod":"default","auto_prefif":"none"}},"match":{"0":{"acl":""}}}}}},"options":{"activeMap":"map1","selectedMap":"map1","merge":False,"templateApply":False}}
        appliancePostBySp(tail_url="routeMaps", data=routeMaps_data, sp=self.sps[0])
        time.sleep(20)


        self.step.genStep("configure overlay named test_overlay_1")
        data_1={"name":"test_overlay_1","topology":{"topologyType":1},"match":{"acl":""},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":[],"backup":[],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","boostTraffic":False,"overlayFallbackOption":3,"internetPolicy":{"policyList":["backhaul_via_overlay"]},"lanDscp":"trust-lan","wanDscp":"be","zoneId":0}
        postGmsRestSession(tail_url="gms/overlays/config", post_data=data_1)
        time.sleep(10)


        test_overlay_1_data={"1":{"0":{"name":"test_overlay_1","id":1,"topology":{"topologyType":2,"hubs":[],"useRegions":False,"externalHubs":[]},"match":{"overlayAcl":"{\"data\":{\"Overlay_test_overlay_1\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},"brownoutThresholds":{"loss":0,"latency":0,"jitter":0},"wanPorts":{"primary":["1"],"backup":["2"],"multiCrossConnect":{}},"bondingPolicy":2,"useBackupOnBrownout":False,"trafficClass":"1","tunnelUsagePolicy":{},"boostTraffic":False,"overlayFallbackOption":"3","lanDscp":"trust-lan","wanDscp":"be","internetPolicy":{"policyList":["backhaul_via_overlay"],"localBreakout":{"primary":[],"backup":[]}},"zoneId":0}}}
        putGmsRestSession(tail_url="gms/overlays/config/regions", put_data=test_overlay_1_data)
        time.sleep(10)

        self.step.genStep("apply overlay test_overlay_1 on vxa")
        #apply_test_overlay_1_data={"1":[self.nepk['offshore6-ecva'],self.nepk['offshore6-ecvb'],self.nepk['offshore6-ecvd']]}
        apply_test_overlay_1_data = [
            {"nePk": self.nepk['offshore6-ecva'], "overlayId": "1"},
            {"nePk": self.nepk['offshore6-ecvb'], "overlayId": "1"},
            {"nePk": self.nepk['offshore6-ecvd'], "overlayId": "1"}
        ]
        postGmsRestSession(tail_url="gms/overlays/association", post_data=apply_test_overlay_1_data)
        time.sleep(90)


        info = self.spsessions[0].execute("show tunnel")

        self.step.genStep("start traffic from tgb1 to tgd1.")
        sendTrafficsOnPortsByTcpPerf(self.tgd1, self.tgb1, ports=['2481'])
        time.sleep(5)

        self.step.genStep("get flows")
        flows = applianceGet("flows?filter=all&uptime=anytime&bytes=total")

        rx_action_1 = ''
        lan_routing_1 = ''
        priority_in_map_1 =''

        self.step.genStep("get flow details for id and seq")
        flowsdetails_1 = self.getAppointedflowDetail(flows, port=2481, id_i=1, seq_i=1)

        rx_action_1 = self.getParaValueInGeneralRoute(flowsdetails_1, para_key='Rx Action')
        lan_routing_1 = self.getParaValueInGeneralRoute(flowsdetails_1, para_key='LAN routing')
        priority_in_map_1 = self.getPriorityInMap(flowsdetails_1, para_key='Priority in Map (ACL)')

        self.step.genStep("rx_action_1:%s" % (rx_action_1))
        #assert_true('to_offshore6-ecvb_test_overlay_1' in rx_action_1)

        self.step.genStep("lan_routing_1:%s" % (lan_routing_1))
        assert_true('HAIRPIN2' in lan_routing_1)

        self.step.genStep("priority_in_map_1:%s" % (priority_in_map_1))
        assert_true('100 (ACL: 110)' in priority_in_map_1)
        time.sleep(1)

        self.step.genStep("stop traffic.")
        abortSendTrafficsByTcpPerf(self.tgd1, self.tgb1)

        self.step.genStep("Make sure enforce overlay is enable on Hub.")
        self.spsessions[0].execute("system enforce-overlay enable")
        time.sleep(10)

        self.step.genStep("start traffic from tgb1 to tgd1.")
        sendTrafficsOnPortsByTcpPerf(self.tgd1, self.tgb1, ports=['2481'])
        time.sleep(5)

        self.step.genStep("get flows")
        flows_2= applianceGet("flows?filter=all&uptime=anytime&bytes=total")

        rx_action_2 = ''
        lan_routing_2 = ''
        priority_in_map_2 =''

        self.step.genStep("get flow details for id and seq")
        flowsdetails_2= self.getAppointedflowDetail(flows_2, port=2481, id_i=0, seq_i=0)

        rx_action_2= self.getParaValueInGeneralRoute(flowsdetails_2, para_key='Rx Action')
        lan_routing_2= self.getParaValueInGeneralRoute(flowsdetails_2, para_key='LAN routing')
        priority_in_map_2= self.getPriorityInMap(flowsdetails_2, para_key='Priority in Map')

        self.step.genStep("rx_action_2:%s" % (rx_action_2))
        assert_true('offshore6-ecvb_test_overlay_1' in rx_action_2)

        self.step.genStep("lan_routing_2:%s" % (lan_routing_2))
        assert_true('HAIRPIN1' in lan_routing_2)

        self.step.genStep("priority_in_map_2:%s" % (priority_in_map_2))
        assert_true('Enforce Overlay (test_overlay_1)' in priority_in_map_2)

        rx_action_3= ''
        lan_routing_3= ''
        priority_in_map_3=''

        self.step.genStep("get flow details for id and seq")
        flowsdetails_3 = self.getAppointedflowDetail(flows_2, port=2481, id_i=1, seq_i=1)

        rx_action_3 = self.getParaValueInGeneralRoute(flowsdetails_3, para_key='Rx Action')
        lan_routing_3 = self.getParaValueInGeneralRoute(flowsdetails_3, para_key='LAN routing')
        priority_in_map_3 = self.getPriorityInMap(flowsdetails_3, para_key='Priority in Map')

        self.step.genStep("rx_action_3:%s" % (rx_action_3))
        assert_true('to_offshore6-ecvd_test_overlay_1' in rx_action_3)

        self.step.genStep("lan_routing_3:%s" % (lan_routing_3))
        assert_true('HAIRPIN2' in lan_routing_3)

        self.step.genStep("priority_in_map_3:%s" % (priority_in_map_3))
        assert_true('Enforce Overlay (test_overlay_1)' in priority_in_map_3)

        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("sotp sending traffic.")
            abortSendTrafficsByTcpPerf(self.tgd1,self.tgb1)

            self.step.genStep("Delete a route on offshore6vxa.")
            routes_configured_data={"prefix":{}}
            appliancePost("subnets3/configured", routes_configured_data)

            self.step.genStep("Delete Overlay.")
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()


            self.step.genStep("Delete offshore6vxa as hub")
            post_data = {"id": self.nepk['offshore6-ecva'], "networkRole": 0}
            postGmsRestSession("appliance/networkRoleAndSite?nePk="+self.nepk['offshore6-ecva'], post_data)

            self.step.genStep("Delete route policies.")
            deleteRoutePolicies(self.spsessions[0])

            self.step.genStep("Delete acl")
            self.spsessions[0].execute("no access-list deny_to_spoke")

            self.spsessions[0].execute("active-flows reset-all")
            time.sleep(10)

            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)












